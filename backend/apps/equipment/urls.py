from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EquipmentViewSet, EquipmentMaintenanceViewSet, EquipmentCalibrationViewSet

router = DefaultRouter()
router.register(r"", EquipmentViewSet, basename="equipment")
router.register(r"maintenance", EquipmentMaintenanceViewSet, basename="equipment-maintenance")
router.register(r"calibrations", EquipmentCalibrationViewSet, basename="equipment-calibration")

urlpatterns = [
    path("", include(router.urls)),
]
