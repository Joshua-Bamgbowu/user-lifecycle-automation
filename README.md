# User Lifecycle Automation Tool

A Python tool that reads a new-hire/termination CSV and creates or locks user accounts on **Rocky Linux**, and does the same in a **simulated Entra ID directory** modeled on Microsoft Graph user objects. Built safe by default: preview mode, timestamped audit logging, and safe re-runs.

## Features
- **Preview by default**: shows every change first; real changes require `--apply`
- **Audit logging**: every action written to `audit.log` with a timestamp
- **Linux accounts**: creates users with `useradd` and locks terminated users with `usermod -L`
- **Simulated Entra ID**: creates users with a license, and disables them and removes the license on termination
- **Lock, not delete**: access is cut immediately while data is kept
- **Safe re-runs**: users who already exist are skipped, not duplicated
- **Fails safe**: bad rows are logged and skipped, not crashed on

## Usage
```bash
python3 lifecycle.py            # preview changes
python3 lifecycle.py --apply    # make changes
python3 lifecycle.py --help
```

## Tested on Rocky Linux 10
Run on a Rocky Linux 10.3 virtual machine, managed over SSH with key-based login.

```
$ python3 lifecycle.py --apply
Entra: created jsmith@lab.example.com with M365_E3 license
Linux: created jsmith
Entra: created mgarcia@lab.example.com with M365_E3 license
Linux: created mgarcia
SKIP Entra disable tlee@lab.example.com: user not found
Linux: locked tlee

$ id jsmith
uid=1002(jsmith) gid=1002(jsmith) groups=1002(jsmith)

$ sudo passwd -S tlee
tlee L 2026-12-15 0 99999 7 -1
```

Running `--apply` a second time skips users who already exist.

## Security notes
- Usernames are checked against a strict pattern before any command runs, which blocks command injection
- Commands are passed as lists, never through a shell
- All test data is fake; logs and generated directory state are excluded via `.gitignore`

## Roadmap
- [x] Linux account creation and locking on Rocky Linux
- [ ] Report "already locked" instead of locking again
- [ ] Live Microsoft Graph backend
