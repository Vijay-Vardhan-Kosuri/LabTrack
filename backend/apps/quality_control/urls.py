from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ControlMaterialViewSet, QCRecordViewSet, QCRuleViewSet

router = DefaultRouter()
router.register(r"control-materials", ControlMaterialViewSet, basename="control-material")
router.register(r"records", QCRecordViewSet, basename="qc-record")
router.register(r"rules", QCRuleViewSet, basename="qc-rule")

urlpatterns = [
    path("", include(router.urls)),
]
