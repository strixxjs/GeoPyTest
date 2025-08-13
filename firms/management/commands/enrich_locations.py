from django.core.management.base import BaseCommand
from django.db import transaction
from geopy.geocoders import Nominatim
from time import sleep

from firms.models import Firm


class Command(BaseCommand):
    help = (
        "Fill state and borough in Firm by address (address) tought geopy/Nominatim.\n"
        "Example: python manage.py enrich_locations --limit 200 --delay 1.0"
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--limit", type=int, default=500,
            help="How many requests for launch (by default 500)"
        )
        parser.add_argument(
            "--delay", type=float, default=1.0,
            help="Pause between requests in seconds (by default 1.0)"
        )
        parser.add_argument(
            "--force", action="store_true",
            help="Restart state/borough"
        )

    def handle(self, *args, **opts):
        limit: int = opts["limit"]
        delay: float = opts["delay"]
        force: bool = opts["force"]

        geocoder = Nominatim(user_agent="geopy-test-demo", timeout=8)

        qs = Firm.objects.all()
        if not force:
            qs = qs.filter(state__isnull=True) | qs.filter(borough__isnull=True)

        qs = (
            qs.exclude(address__isnull=True)
              .exclude(address__exact="")
              .order_by("id")[:limit]
        )

        total = qs.count()
        if total == 0:
            self.stdout.write(self.style.WARNING("No records for enrichment."))
            return

        self.stdout.write(self.style.SUCCESS(f"To processing: {total} records."))

        for idx, firm in enumerate(qs, start=1):
            addr_text = firm.address.strip()
            try:
                loc = geocoder.geocode(addr_text, addressdetails=True)

                if not loc:
                    loc = geocoder.geocode(f"{addr_text}, USA", addressdetails=True)

                if not loc or not getattr(loc, "raw", None):
                    self.stdout.write(f"[{idx}/{total}] NOT FOUND: {addr_text}")
                    sleep(delay)
                    continue

                addr = loc.raw.get("address", {}) or {}

                state = addr.get("state") or addr.get("state_district")
                borough = (
                    addr.get("borough")
                    or addr.get("county")
                    or addr.get("city_district")
                    or addr.get("suburb")
                )

                if not state and not borough:
                    self.stdout.write(f"[{idx}/{total}] NO COMPONENTS: {addr_text}")
                    sleep(delay)
                    continue

                updated_fields = []
                if state and (force or not firm.state):
                    firm.state = state
                    updated_fields.append("state")
                if borough and (force or not firm.borough):
                    firm.borough = borough
                    updated_fields.append("borough")

                if updated_fields:
                    with transaction.atomic():
                        firm.save(update_fields=updated_fields)

                    self.stdout.write(
                        f"[{idx}/{total}] OK: {addr_text} -> "
                        f"state={firm.state or '-'}, borough={firm.borough or '-'}"
                    )
                else:
                    self.stdout.write(f"[{idx}/{total}] SKIP (already set): {addr_text}")

            except Exception as e:
                self.stdout.write(self.style.ERROR(f"[{idx}/{total}] ERROR {addr_text}: {e}"))

            sleep(delay)

        self.stdout.write(self.style.SUCCESS("Готово."))