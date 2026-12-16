import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from management.models import Disease, Pesticide, Prevention

DEFAULT_FIXTURE = Path(__file__).resolve().parents[2] / "fixtures" / "diseases.json"


class Command(BaseCommand):
    help = "Create or update the disease knowledge base from a JSON file (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument("--file", default=str(DEFAULT_FIXTURE))

    @transaction.atomic
    def handle(self, *args, **options):
        records = json.loads(Path(options["file"]).read_text(encoding="utf-8"))
        for record in records:
            disease, created = Disease.objects.update_or_create(
                label=record["label"],
                defaults={"name": record["name"], "cause": record["cause"], "cure": record["cure"]},
            )
            disease.preventions.all().delete()
            disease.pesticides.all().delete()
            Prevention.objects.bulk_create(
                Prevention(disease=disease, **item) for item in record.get("preventions", [])
            )
            Pesticide.objects.bulk_create(
                Pesticide(disease=disease, **item) for item in record.get("pesticides", [])
            )
            self.stdout.write(f"{'created' if created else 'updated'} {disease.label}")
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(records)} diseases."))
