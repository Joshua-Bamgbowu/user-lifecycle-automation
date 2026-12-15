import csv
import logging

DRY_RUN = True

logging.basicConfig(
    filename="audit.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

with open("data/sample_users.csv") as file:
    reader = csv.DictReader(file)
    for row in reader:
        if DRY_RUN:
            message = f"[DRY RUN] WOULD {row['action']} {row['username']} ({row['department']})"
        else:
            message = f"Running: {row['action']} {row['username']}"
        print(message)
        logging.info(message)

