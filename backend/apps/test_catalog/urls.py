from django.urls import include, path

from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("categories", views.TestCategoryViewSet, basename="test-categories")
router.register("tests", views.DiagnosticTestViewSet, basename="diagnostic-tests")
router.register("packages", views.TestPackageViewSet, basename="test-packages")
router.register("orders", views.TestOrderViewSet, basename="test-orders")

urlpatterns = [path("", include(router.urls))]
