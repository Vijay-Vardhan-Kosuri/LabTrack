"""
LabTrack URL Configuration
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

urlpatterns = [
    # Django admin
    path("admin/", admin.site.urls),
    # API v1
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/patients/", include("apps.patients.urls")),
    path("api/v1/appointments/", include("apps.appointments.urls")),
    path("api/v1/test-catalog/", include("apps.test_catalog.urls")),
    path("api/v1/billing/", include("apps.billing.urls")),
    path("api/v1/samples/", include("apps.sample_collection.urls")),
    path("api/v1/sample-tracking/", include("apps.sample_tracking.urls")),
    path("api/v1/test-allocation/", include("apps.test_allocation.urls")),
    path("api/v1/laboratory/", include("apps.laboratory.urls")),
    path("api/v1/equipment/", include("apps.equipment.urls")),
    path("api/v1/inventory/", include("apps.inventory.urls")),
    path("api/v1/quality-control/", include("apps.quality_control.urls")),
    path("api/v1/results/", include("apps.results.urls")),
    path("api/v1/reports/", include("apps.reports.urls")),
    path("api/v1/notifications/", include("apps.notifications.urls")),
    path("api/v1/audit/", include("apps.audit.urls")),
    path("api/v1/analytics/", include("apps.analytics.urls")),
    path("api/v1/administration/", include("apps.administration.urls")),
    # API documentation
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]

if settings.DEBUG:
    try:
        import debug_toolbar

        urlpatterns = [
            path("__debug__/", include(debug_toolbar.urls)),
        ] + urlpatterns
    except ImportError:
        pass
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
