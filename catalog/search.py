from dataclasses import dataclass

from django.conf import settings
from django.contrib.postgres.search import (
    SearchQuery,
    SearchRank,
    TrigramWordSimilarity,
)
from django.db.models import F, Q, QuerySet

from catalog.models import Category, Product, Tag

SEARCH_CONFIG = "english"
TRIGRAM_THRESHOLD = 0.3


@dataclass(frozen=True)
class CatalogQuery:
    q: str
    category_slug: str
    tag_slugs: tuple[str, ...]
    page: int


def _param_list(params, key):
    if hasattr(params, "getlist"):
        return params.getlist(key)
    value = params.get(key)
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value]


def parse_catalog_query(params) -> CatalogQuery:
    raw_q = (params.get("q") or "").strip()
    q = " ".join(raw_q.split())[: settings.CATALOG_MAX_QUERY_LENGTH]

    category_slug = (params.get("category") or "").strip()

    tag_slugs = []
    seen = set()
    for value in _param_list(params, "tag"):
        for part in str(value).split(","):
            slug = part.strip()
            if slug and slug not in seen:
                seen.add(slug)
                tag_slugs.append(slug)

    try:
        page = int(params.get("page") or 1)
    except (TypeError, ValueError):
        page = 1
    if page < 1:
        page = 1

    return CatalogQuery(
        q=q,
        category_slug=category_slug,
        tag_slugs=tuple(tag_slugs),
        page=page,
    )


def catalog_queryset(query: CatalogQuery) -> QuerySet[Product]:
    products = Product.objects.select_related("category").prefetch_related("tags")

    if query.category_slug:
        products = products.filter(category__slug=query.category_slug)

    for slug in query.tag_slugs:
        products = products.filter(tags__slug=slug)

    products = products.distinct()

    if query.q:
        return _apply_text_search(products, query.q)
    return products.order_by("name")


def _apply_text_search(products: QuerySet[Product], q: str) -> QuerySet[Product]:
    search_query = SearchQuery(q, config=SEARCH_CONFIG, search_type="websearch")
    full_text = products.filter(search_vector=search_query).annotate(
        rank=SearchRank(F("search_vector"), search_query),
    )
    if full_text.exists():
        return full_text.order_by("-rank", "name")

    return (
        products.annotate(
            name_similarity=TrigramWordSimilarity(q, "name"),
            description_similarity=TrigramWordSimilarity(q, "description"),
        )
        .filter(
            Q(name_similarity__gte=TRIGRAM_THRESHOLD)
            | Q(description_similarity__gte=TRIGRAM_THRESHOLD)
        )
        .order_by("-name_similarity", "-description_similarity", "name")
    )


def filter_choices():
    return {
        "categories": Category.objects.all(),
        "tags": Tag.objects.all(),
    }
