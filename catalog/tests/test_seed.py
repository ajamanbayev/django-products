from django.core.management import call_command
from django.test import TestCase

from catalog.models import Product


class SeedCatalogTests(TestCase):
    def test_seed_loads_sample_products_and_is_idempotent(self):
        call_command("seed_catalog")
        first_count = Product.objects.count()
        self.assertGreaterEqual(first_count, 30)
        self.assertTrue(
            Product.objects.filter(description__icontains="rainfly").exists()
        )

        call_command("seed_catalog")
        self.assertEqual(Product.objects.count(), first_count)

    def test_seeded_search_vector_is_populated(self):
        call_command("seed_catalog")
        product = Product.objects.get(slug="ridgeline-2")
        self.assertIsNotNone(product.search_vector)
