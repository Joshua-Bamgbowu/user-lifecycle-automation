# user-lifecycle-automation
Python tool that provisions and deprovisions user accounts from a CSV, with dry-run mode and audit logging
# User Lifecycle Automation Tool

A Python tool that reads a new-hire/termination CSV and provisions or deprovisions users in a **mock Entra ID directory** modeled on Microsoft Graph user objects. Built with security defaults: dry run by default, timestamped audit logging, and safe re-runs.

## Features
- **Dry run by default**: previews every change; real changes require `--apply`
- **Audit logging**: every action written to `audit.log` with a timestamp (accounting)
- **Create**: adds the user with `userPrincipalName`, department, and an M365 license
- **Disable (not delete)**: sets `accountEnabled` to false and removes licenses, so access is cut immediately while data is preserved
- **Idempotent**: re-running skips users who already exist instead of duplicating them
- **Fails safe**: unknown actions or missing users are logged and skipped, not crashed on

## Usage
```bash
python3 lifecycle.py            # preview changes (dry run)
python3 lifecycle.py --apply    # make changes
python3 lifecycle.py --help
```

## Sample output
```
[DRY RUN] WOULD create jsmith@lab.example.com (Finance)
[DRY RUN] WOULD create mgarcia@lab.example.com (HR)
[DRY RUN] WOULD disable tlee@lab.example.com (IT)
```

## Design notes
- All test data is fake; logs and generated directory state are excluded via `.gitignore`
- Directory actions are isolated in functions so the mock can be swapped for a live Microsoft Graph connection

## Roadmap
- [ ] Linux account provisioning (`useradd` / account locking) on Rocky Linux
- [ ] Live Microsoft Graph backend
