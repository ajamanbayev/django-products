from django.conf import settings
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET

from catalog.models import Product
from catalog.search import catalog_queryset, filter_choices, parse_catalog_query


def _page_payload(request):
    query = parse_catalog_query(request.GET)
    queryset = catalog_queryset(query)
    paginator = Paginator(queryset, settings.CATALOG_PAGE_SIZE)
    page = paginator.get_page(query.page)
    return query, page


@require_GET
def product_list(request):
    query, page = _page_payload(request)
    choices = filter_choices()
    selected_tags = set(query.tag_slugs)
    return render(
        request,
        "catalog/product_list.html",
        {
            "query": query,
            "page": page,
            "products": page.object_list,
            "categories": choices["categories"],
            "tags": choices["tags"],
            "selected_tags": selected_tags,
            "result_count": page.paginator.count,
        },
    )


@require_GET
def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category").prefetch_related("tags"),
        slug=slug,
    )
    return render(request, "catalog/product_detail.html", {"product": product})


@require_GET
def product_search_api(request):
    query, page = _page_payload(request)
    results = []
    for product in page.object_list:
        results.append(
            {
                "name": product.name,
                "slug": product.slug,
                "description": product.description,
                "category": product.category.slug,
                "tags": [tag.slug for tag in product.tags.all()],
            }
        )
    return JsonResponse(
        {
            "q": query.q,
            "category": query.category_slug,
            "tags": list(query.tag_slugs),
            "page": page.number,
            "page_size": settings.CATALOG_PAGE_SIZE,
            "total": page.paginator.count,
            "results": results,
        }
    )
