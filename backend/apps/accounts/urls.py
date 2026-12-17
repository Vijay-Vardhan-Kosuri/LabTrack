"""
LabTrack Accounts URL Patterns
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

router = DefaultRouter()
router.register("users", views.UserViewSet, basename="users")
router.register("roles", views.RoleViewSet, basename="roles")
router.register("permissions", views.PermissionViewSet, basename="permissions")

urlpatterns = [
    # Authentication
    path("register/", views.RegisterView.as_view(), name="auth-register"),
    path("login/", views.LoginView.as_view(), name="auth-login"),
    path("logout/", views.LogoutView.as_view(), name="auth-logout"),
    path("token/refresh/", TokenRefreshView.as_view(), name="auth-token-refresh"),

    # Profile
    path("me/", views.MeView.as_view(), name="auth-me"),
    path("change-password/", views.ChangePasswordView.as_view(), name="auth-change-password"),

    # Password reset
    path("password-reset/", views.PasswordResetRequestView.as_view(), name="auth-password-reset"),
    path("password-reset/confirm/", views.PasswordResetConfirmView.as_view(), name="auth-password-reset-confirm"),

    # Email verification
    path("verify-email/", views.EmailVerificationView.as_view(), name="auth-verify-email"),

    # Login history (own)
    path("login-history/", views.LoginHistoryView.as_view(), name="auth-login-history"),

    # Admin user/role management
    path("", include(router.urls)),
]
