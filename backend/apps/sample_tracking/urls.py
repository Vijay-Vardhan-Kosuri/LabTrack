from django.urls import include, path

from rest_framework.routers import DefaultRouter

from .views import SampleTrackingEventViewSet

router = DefaultRouter()
router.register(r"tracking-events", SampleTrackingEventViewSet, basename="sample-tracking-event")

urlpatterns = [
    path("", include(router.urls)),
]
