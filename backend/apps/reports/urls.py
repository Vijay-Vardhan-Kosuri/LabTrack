from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DiagnosticReportViewSet

router = DefaultRouter()
router.register(r"", DiagnosticReportViewSet, basename="diagnostic-report")

urlpatterns = [
    path("", include(router.urls)),
]
