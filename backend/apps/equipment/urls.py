from django.urls import include, path

from rest_framework.routers import DefaultRouter

from .views import (
    EquipmentCalibrationViewSet,
    EquipmentMaintenanceViewSet,
    EquipmentViewSet,
)

router = DefaultRouter()
router.register(r"", EquipmentViewSet, basename="equipment")
router.register(r"maintenance", EquipmentMaintenanceViewSet, basename="equipment-maintenance")
router.register(r"calibrations", EquipmentCalibrationViewSet, basename="equipment-calibration")

urlpatterns = [
    path("", include(router.urls)),
]
