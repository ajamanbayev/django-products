from django.contrib.postgres.search import SearchVector
from django.core.management.base import BaseCommand

from catalog.models import Product


class Command(BaseCommand):
    help = "Rebuild stored search vectors for every product."

    def handle(self, *args, **options):
        updated = Product.objects.update(
            search_vector=(
                SearchVector("name", weight="A", config="english")
                + SearchVector("description", weight="B", config="english")
            )
        )
        self.stdout.write(self.style.SUCCESS(f"Updated {updated} search vectors."))
