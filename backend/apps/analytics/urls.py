from django.urls import path

from .views import (
    AccountantDashboardView,
    LabDashboardView,
    PathologistDashboardView,
    SuperAdminDashboardView,
    TechnicianDashboardView,
)

urlpatterns = [
    path("super-admin/", SuperAdminDashboardView.as_view(), name="dashboard-super-admin"),
    path("lab/", LabDashboardView.as_view(), name="dashboard-lab"),
    path("technician/", TechnicianDashboardView.as_view(), name="dashboard-technician"),
    path("pathologist/", PathologistDashboardView.as_view(), name="dashboard-pathologist"),
    path("accountant/", AccountantDashboardView.as_view(), name="dashboard-accountant"),
]
