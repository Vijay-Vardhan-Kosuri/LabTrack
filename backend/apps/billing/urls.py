from django.urls import include, path

from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("invoices", views.InvoiceViewSet, basename="invoices")
router.register("payments", views.PaymentViewSet, basename="payments")
router.register("refunds", views.RefundViewSet, basename="refunds")

urlpatterns = [path("", include(router.urls))]
