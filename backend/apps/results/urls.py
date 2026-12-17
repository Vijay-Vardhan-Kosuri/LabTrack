from django.urls import include, path

from rest_framework.routers import DefaultRouter

from .views import TestResultViewSet

router = DefaultRouter()
router.register(r"", TestResultViewSet, basename="test-result")

urlpatterns = [
    path("", include(router.urls)),
]
