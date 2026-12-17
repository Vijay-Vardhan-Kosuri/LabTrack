from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("", views.LaboratoryViewSet, basename="laboratories")
router.register("departments", views.DepartmentViewSet, basename="departments")

urlpatterns = [
    path("", include(router.urls)),
]
