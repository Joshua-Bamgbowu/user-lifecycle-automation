import argparse
import csv
import json
import logging
import re
import subprocess
import sys
from pathlib import Path

DIRECTORY_FILE = Path("data/mock_entra.json")
DOMAIN = "lab.example.com"
USERNAME_PATTERN = re.compile(r"^[a-z_][a-z0-9_-]{0,31}$")
ON_LINUX = sys.platform.startswith("linux")

parser = argparse.ArgumentParser(description="User lifecycle automation tool")
parser.add_argument("--apply", action="store_true", help="Make real changes (default is dry run)")
args = parser.parse_args()
DRY_RUN = not args.apply

logging.basicConfig(
    filename="audit.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


# ---------- Mock Entra ID directory ----------

def load_directory():
    if DIRECTORY_FILE.exists():
        return json.loads(DIRECTORY_FILE.read_text())
    return {"users": []}


def save_directory(directory):
    DIRECTORY_FILE.write_text(json.dumps(directory, indent=2))


def find_user(directory, upn):
    for user in directory["users"]:
        if user["userPrincipalName"] == upn:
            return user
    return None


def entra_create(directory, row, username):
    upn = f"{username}@{DOMAIN}"
    if find_user(directory, upn):
        return f"SKIP Entra create {upn}: already exists"
    directory["users"].append({
        "userPrincipalName": upn,
        "displayName": f"{row['first_name']} {row['last_name']}",
        "department": row["department"],
        "accountEnabled": True,
        "assignedLicenses": ["M365_E3"],
    })
    return f"Entra: created {upn} with M365_E3 license"


def entra_disable(directory, row, username):
    upn = f"{username}@{DOMAIN}"
    user = find_user(directory, upn)
    if not user:
        return f"SKIP Entra disable {upn}: user not found"
    user["accountEnabled"] = False
    user["assignedLicenses"] = []
    return f"Entra: disabled {upn} and removed licenses"


# ---------- Linux accounts ----------

def run(command):
    result = subprocess.run(command, capture_output=True, text=True)
    return result.returncode == 0, result.stderr.strip()


def linux_user_exists(username):
    ok, _ = run(["id", username])
    return ok


def linux_create(directory, row, username):
    if linux_user_exists(username):
        return f"SKIP Linux create {username}: already exists"
    full_name = f"{row['first_name']} {row['last_name']}"
    ok, error = run(["sudo", "useradd", "-m", "-c", full_name, username])
    return f"Linux: created {username}" if ok else f"ERROR Linux create {username}: {error}"


def linux_lock(directory, row, username):
    if not linux_user_exists(username):
        return f"SKIP Linux disable {username}: user not found"
    ok, error = run(["sudo", "usermod", "-L", username])
    return f"Linux: locked {username}" if ok else f"ERROR Linux lock {username}: {error}"


TARGETS = [("Entra", {"create": entra_create, "disable": entra_disable})]
if ON_LINUX:
    TARGETS.append(("Linux", {"create": linux_create, "disable": linux_lock}))

directory = load_directory()

with open("data/sample_users.csv") as file:
    for row in csv.DictReader(file):
        username = row["username"].strip().lower()
        action = row["action"].strip().lower()
        messages = []
        if not USERNAME_PATTERN.match(username):
            messages.append(f"ERROR invalid username '{row['username']}': skipped")
        elif action not in ("create", "disable"):
            messages.append(f"ERROR unknown action '{action}' for {username}: skipped")
        else:
            for name, actions in TARGETS:
                if DRY_RUN:
                    messages.append(f"[DRY RUN] WOULD {action} {username} in {name} ({row['department']})")
                else:
                    messages.append(actions[action](directory, row, username))
        for message in messages:
            print(message)
            logging.info(message)

if not DRY_RUN:
    save_directory(directory)
