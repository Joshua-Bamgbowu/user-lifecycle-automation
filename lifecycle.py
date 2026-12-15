import argparse
import csv
import json
import logging
from pathlib import Path

DIRECTORY_FILE = Path("data/mock_entra.json")
DOMAIN = "lab.example.com"

parser = argparse.ArgumentParser(description="User lifecycle automation tool")
parser.add_argument("--apply", action="store_true", help="Make real changes (default is dry run)")
args = parser.parse_args()
DRY_RUN = not args.apply

logging.basicConfig(
    filename="audit.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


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


def create_user(directory, row, upn):
    if find_user(directory, upn):
        return f"SKIP create {upn}: already exists"
    directory["users"].append({
        "userPrincipalName": upn,
        "displayName": f"{row['first_name']} {row['last_name']}",
        "department": row["department"],
        "accountEnabled": True,
        "assignedLicenses": ["M365_E3"],
    })
    return f"Created {upn} with M365_E3 license"


def disable_user(directory, row, upn):
    user = find_user(directory, upn)
    if not user:
        return f"SKIP disable {upn}: user not found"
    user["accountEnabled"] = False
    user["assignedLicenses"] = []
    return f"Disabled {upn} and removed licenses"


ACTIONS = {"create": create_user, "disable": disable_user}

directory = load_directory()

with open("data/sample_users.csv") as file:
    for row in csv.DictReader(file):
        upn = f"{row['username']}@{DOMAIN}"
        action = ACTIONS.get(row["action"])
        if action is None:
            message = f"ERROR unknown action '{row['action']}' for {upn}"
        elif DRY_RUN:
            message = f"[DRY RUN] WOULD {row['action']} {upn} ({row['department']})"
        else:
            message = action(directory, row, upn)
        print(message)
        logging.info(message)

if not DRY_RUN:
    save_directory(directory)
