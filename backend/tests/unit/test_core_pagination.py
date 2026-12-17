"""Unit tests for StandardResultsPagination."""
from rest_framework.test import APIRequestFactory
from apps.core.pagination import StandardResultsPagination


class TestPagination:
    def test_pagination_page_size_bounds(self):
        factory = APIRequestFactory()
        req = factory.get("/?page=1&page_size=10")
        paginator = StandardResultsPagination()
        items = list(range(25))
        from rest_framework.request import Request
        drf_req = Request(req)
        page = paginator.paginate_queryset(items, drf_req)
        assert len(page) == 10
