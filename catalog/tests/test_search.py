from django.test import TestCase
from django.urls import reverse

from catalog.models import Product
from catalog.search import catalog_queryset, parse_catalog_query
from catalog.tests.factories import make_catalog


class CatalogSearchTests(TestCase):
    def setUp(self):
        self.data = make_catalog()

    def names(self, params):
        query = parse_catalog_query(params)
        return list(catalog_queryset(query).values_list("name", flat=True))

    def test_search_matches_description_when_name_does_not_contain_term(self):
        names = self.names({"q": "rainfly"})
        self.assertEqual(names, ["Ridgeline 2"])
        self.assertNotIn("rainfly", self.data["ridgeline"].name.lower())
        self.assertNotIn("Rain Cover 50", names)

    def test_search_is_case_insensitive(self):
        self.assertEqual(self.names({"q": "RAINFLY"}), ["Ridgeline 2"])

    def test_search_stems_related_words(self):
        names = self.names({"q": "reflect"})
        self.assertIn("Nimbus Insulated Pad", names)

    def test_partial_word_matches_with_trigram(self):
        names = self.names({"q": "rainfl"})
        self.assertIn("Ridgeline 2", names)

    def test_category_filter(self):
        names = self.names({"category": "sleep"})
        self.assertEqual(names, ["Nimbus Insulated Pad"])

    def test_single_tag_filter(self):
        names = self.names({"tag": "family"})
        self.assertEqual(names, ["Meadow Dome 4"])

    def test_multiple_tags_require_every_tag(self):
        names = self.names({"tag": ["waterproof", "ultralight"]})
        self.assertEqual(names, ["Ridgeline 2"])

    def test_search_and_filters_combine_in_one_query(self):
        names = self.names(
            {
                "q": "tent",
                "category": "tents",
                "tag": ["waterproof", "ultralight"],
            }
        )
        self.assertEqual(names, ["Ridgeline 2"])

    def test_combined_filters_can_return_no_rows(self):
        names = self.names({"q": "rainfly", "category": "sleep"})
        self.assertEqual(names, [])

    def test_empty_search_lists_products_by_name(self):
        names = self.names({})
        self.assertEqual(
            names,
            [
                "Meadow Dome 4",
                "Nimbus Insulated Pad",
                "Rain Cover 50",
                "Ridgeline 2",
            ],
        )

    def test_unknown_category_returns_no_products(self):
        self.assertEqual(self.names({"category": "does-not-exist"}), [])

    def test_unknown_tag_returns_no_products(self):
        self.assertEqual(self.names({"tag": "does-not-exist"}), [])

    def test_blank_and_whitespace_query_are_ignored(self):
        self.assertEqual(len(self.names({"q": "   "})), 4)

    def test_query_is_truncated_to_max_length(self):
        query = parse_catalog_query({"q": "a" * 500})
        self.assertEqual(len(query.q), 200)

    def test_invalid_page_falls_back_to_first_page(self):
        query = parse_catalog_query({"page": "nope"})
        self.assertEqual(query.page, 1)
        query = parse_catalog_query({"page": "-3"})
        self.assertEqual(query.page, 1)

    def test_sql_looking_input_does_not_error(self):
        names = self.names({"q": "'; DROP TABLE catalog_product; --"})
        self.assertEqual(names, [])
        self.assertEqual(Product.objects.count(), 4)

    def test_comma_separated_tags_are_accepted(self):
        names = self.names({"tag": "waterproof,ultralight"})
        self.assertEqual(names, ["Ridgeline 2"])


class CatalogViewTests(TestCase):
    def setUp(self):
        make_catalog()

    def test_list_page_renders_search_form(self):
        response = self.client.get(reverse("catalog:product_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Search descriptions")
        self.assertContains(response, "Ridgeline 2")
        self.assertContains(response, "Rain Cover 50")

    def test_list_page_applies_combined_filters(self):
        response = self.client.get(
            reverse("catalog:product_list"),
            {"q": "rainfly", "category": "tents", "tag": "waterproof"},
        )
        self.assertContains(response, "Ridgeline 2")
        self.assertNotContains(response, "Meadow Dome 4")
        self.assertNotContains(response, "Nimbus Insulated Pad")

    def test_detail_page(self):
        response = self.client.get(
            reverse("catalog:product_detail", kwargs={"slug": "ridgeline-2"})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "rainfly")

    def test_missing_product_returns_404(self):
        response = self.client.get(
            reverse("catalog:product_detail", kwargs={"slug": "missing"})
        )
        self.assertEqual(response.status_code, 404)

    def test_api_combines_search_and_filters(self):
        response = self.client.get(
            reverse("catalog:product_search_api"),
            {"q": "tent", "category": "tents", "tag": "family"},
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["total"], 1)
        self.assertEqual(payload["results"][0]["slug"], "meadow-dome-4")

    def test_api_rejects_post(self):
        response = self.client.post(reverse("catalog:product_search_api"))
        self.assertEqual(response.status_code, 405)
