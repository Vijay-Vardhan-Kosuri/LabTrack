from django.urls import include, path

from rest_framework.routers import DefaultRouter

from .views import TestAllocationViewSet

router = DefaultRouter()
router.register(r"", TestAllocationViewSet, basename="test-allocation")

urlpatterns = [
    path("", include(router.urls)),
]
