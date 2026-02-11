import csv
from pathlib import Path

from django.core.management.base import BaseCommand

from routes.models import FuelStation


class Command(BaseCommand):
    help = "Import fuel prices from CSV"

    def handle(self, *args, **options) -> None:
        csv_path = Path("data/fuel-prices-for-be-assessment.csv")
        if not csv_path.exists():
            self.stderr.write(f"CSV file not found: {csv_path}")
            return
        created = 0
        updated = 0
        skipped = 0
        with csv_path.open(newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                self.stdout.write(f"Processing OPIS ID: {row.get('OPIS Truckstop ID')}")
                try:
                    opis_id = int(row["OPIS Truckstop ID"])
                    opis_id = int(row["OPIS Truckstop ID"])
                    price = float(row["Retail Price"])
                    _, was_created = FuelStation.objects.update_or_create(
                        opis_id=opis_id,
                        defaults={
                            "name": row["Truckstop Name"],
                            "address": row["Address"],
                            "city": row["City"],
                            "state": row["State"].upper(),
                            "price_per_gallon": price,
                        },
                    )
                    if was_created:
                        created += 1
                    else:
                        updated += 1
                except Exception as exc:  # noqa: BLE001
                    skipped += 1
                    self.stderr.write(
                        f"Skipping OPIS ID {row.get('OPIS Truckstop ID')} due to {exc}",
                    )
        self.stdout.write(
            self.style.SUCCESS(
                f"Import finished | Created: {created} | Updated: {updated} | Skipped: {skipped}",  # noqa: E501
            ),
        )
