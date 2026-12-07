
import json
from pathlib import Path

from app.database.database import (
    initialize_database,
    import_tickets,
    get_all_tickets,
)

BACKEND_DIR = Path(__file__).resolve().parent
BACKUP_FILE = BACKEND_DIR / "tickets_backup.json"


def main():
    print("Initializing ResolveIQ database...")

    initialize_database()

    print("Reading ticket backup...")

    with open(BACKUP_FILE, "r", encoding="utf-8-sig") as file:
        backup_data = json.load(file)

    # The PowerShell export may wrap the ticket list in "value".
    if isinstance(backup_data, dict):
        tickets = backup_data.get("value", [])
    else:
        tickets = backup_data

    if not isinstance(tickets, list):
        raise ValueError("Backup does not contain a valid ticket list.")

    print(f"Tickets found in backup: {len(tickets)}")

    import_tickets(tickets)

    saved_tickets = get_all_tickets()

    print(f"Tickets currently saved in database: {len(saved_tickets)}")
    print("Ticket import completed!")


if __name__ == "__main__":
    main()
