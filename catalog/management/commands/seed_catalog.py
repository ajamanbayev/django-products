import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Category, Product, Tag

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "catalog.json"


class Command(BaseCommand):
    help = "Load the sample outdoor catalog. Safe to run more than once."

    def add_arguments(self, parser):
        parser.add_argument(
            "--bulk",
            type=int,
            default=0,
            help="Also insert this many generated products for scale checks.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        payload = json.loads(DATA_PATH.read_text())
        categories = {}
        for item in payload["categories"]:
            category, _ = Category.objects.update_or_create(
                slug=item["slug"],
                defaults={"name": item["name"]},
            )
            categories[item["slug"]] = category

        tags = {}
        for item in payload["tags"]:
            tag, _ = Tag.objects.update_or_create(
                slug=item["slug"],
                defaults={"name": item["name"]},
            )
            tags[item["slug"]] = tag

        for item in payload["products"]:
            product, _ = Product.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "name": item["name"],
                    "description": item["description"],
                    "category": categories[item["category"]],
                },
            )
            product.tags.set([tags[slug] for slug in item["tags"]])

        bulk = options["bulk"]
        if bulk:
            self._insert_bulk(bulk, list(categories.values()), list(tags.values()))

        self.stdout.write(
            self.style.SUCCESS(
                f"Catalog ready: {Product.objects.count()} products, "
                f"{Category.objects.count()} categories, {Tag.objects.count()} tags."
            )
        )

    def _insert_bulk(self, count, categories, tags):
        existing = set(Product.objects.values_list("slug", flat=True))
        created = 0
        batch = []
        tag_cycle = tags or [None]
        for index in range(count):
            slug = f"generated-{index:06d}"
            if slug in existing:
                continue
            category = categories[index % len(categories)]
            batch.append(
                Product(
                    name=f"Generated item {index:06d}",
                    slug=slug,
                    description=(
                        f"Generated catalog row {index} for scale checks. "
                        f"Mentions rainfly, insulated pad, or bear canister on a rotating basis: "
                        f"{['rainfly', 'insulated pad', 'bear canister'][index % 3]}."
                    ),
                    category=category,
                )
            )
            if len(batch) >= 500:
                created += self._flush_bulk(batch, tag_cycle)
                batch = []
        if batch:
            created += self._flush_bulk(batch, tag_cycle)
        self.stdout.write(f"Inserted {created} generated products.")

    def _flush_bulk(self, batch, tags):
        Product.objects.bulk_create(batch)
        through = Product.tags.through
        links = []
        stored = {
            product.slug: product
            for product in Product.objects.filter(slug__in=[item.slug for item in batch])
        }
        for offset, item in enumerate(batch):
            product = stored[item.slug]
            tag = tags[offset % len(tags)]
            if tag is not None:
                links.append(through(product_id=product.id, tag_id=tag.id))
        through.objects.bulk_create(links, ignore_conflicts=True)
        return len(batch)
