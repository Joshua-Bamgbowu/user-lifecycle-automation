import csv

DRY_RUN = True

with open("data/sample_users.csv") as file:
    reader = csv.DictReader(file)
    for row in reader:
        if DRY_RUN:
            print(f"[DRY RUN] WOULD {row['action']} {row['username']} ({row['department']})")
        else:
            print(f"Running: {row['action']} {row['username']}")
