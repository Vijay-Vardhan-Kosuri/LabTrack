from django.urls import include, path

from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("doctors", views.DoctorViewSet, basename="doctors")
router.register("", views.PatientViewSet, basename="patients")

urlpatterns = [path("", include(router.urls))]
