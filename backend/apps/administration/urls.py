from django.urls import path

from .views import SystemConfigView

urlpatterns = [
    path("config/", SystemConfigView.as_view(), name="system-config"),
    path("config/<str:key>/", SystemConfigView.as_view(), name="system-config-detail"),
]
