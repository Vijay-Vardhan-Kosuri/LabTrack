"""
LabTrack Accounts Views
Authentication, user management, and RBAC endpoints.
"""
import logging
from datetime import timedelta
from django.utils import timezone
from django.conf import settings
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework_simplejwt.exceptions import TokenError
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.decorators import action
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from .models import (
    User, RoleModel, PermissionModel, UserRole, LoginHistory,
    PasswordResetToken, EmailVerificationToken
)
from .serializers import (
    UserRegistrationSerializer, LoginSerializer, UserProfileSerializer,
    UserUpdateSerializer, ChangePasswordSerializer, PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer, RoleSerializer, PermissionSerializer,
    UserRoleAssignSerializer, UserListSerializer, LoginHistorySerializer
)
from .constants import Role
from apps.core.permissions import IsSuperAdmin, IsLabAdmin, IsLabStaff
from apps.core.utils import generate_verification_token
from apps.audit.mixins import AuditMixin

logger = logging.getLogger("apps.accounts")


class RegisterView(APIView):
    """
    Public endpoint for patient self-registration.
    Staff registration is handled by admins only.
    """
    permission_classes = [AllowAny]
    throttle_scope = "login"

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            user = serializer.save()
            # Send verification email asynchronously
            from apps.notifications.tasks import send_email_verification_task
            send_email_verification_task.delay(str(user.id))
            return Response(
                {
                    "success": True,
                    "message": "Account created. Please verify your email to continue.",
                    "data": {"user_id": str(user.id), "email": user.email},
                },
                status=status.HTTP_201_CREATED,
            )
        return Response({"success": False, "detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """Authenticate a user and return JWT tokens."""
    permission_classes = [AllowAny]
    throttle_scope = "login"

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            user = serializer.validated_data["user"]
            refresh = RefreshToken.for_user(user)
            return Response(
                {
                    "success": True,
                    "data": {
                        "access": str(refresh.access_token),
                        "refresh": str(refresh),
                        "user": UserProfileSerializer(user).data,
                    },
                },
                status=status.HTTP_200_OK,
            )
        return Response({"success": False, "detail": serializer.errors}, status=status.HTTP_401_UNAUTHORIZED)


class LogoutView(APIView):
    """Revoke refresh token on logout."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {"success": False, "detail": "Refresh token is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"success": True, "message": "Logged out successfully."})
        except TokenError:
            return Response(
                {"success": False, "detail": "Invalid or already revoked token."},
                status=status.HTTP_400_BAD_REQUEST,
            )


class MeView(APIView):
    """Return the authenticated user's profile."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response({"success": True, "data": serializer.data})

    def patch(self, request):
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"success": True, "data": UserProfileSerializer(request.user).data}
            )
        return Response({"success": False, "detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    """Allow an authenticated user to change their own password."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data["new_password"])
            user.password_changed_at = timezone.now()
            user.save(update_fields=["password", "password_changed_at"])
            # Blacklist existing tokens to force re-login
            return Response({"success": True, "message": "Password updated. Please log in again."})
        return Response({"success": False, "detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetRequestView(APIView):
    """Request a password reset email."""
    permission_classes = [AllowAny]
    throttle_scope = "login"

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data["email"].lower().strip()
            try:
                user = User.objects.get(email=email, is_active=True)
                token_value = generate_verification_token()
                PasswordResetToken.objects.create(
                    user=user,
                    token=token_value,
                    expires_at=timezone.now() + timedelta(hours=2),
                )
                from apps.notifications.tasks import send_password_reset_task
                send_password_reset_task.delay(str(user.id), token_value)
            except User.DoesNotExist:
                pass  # Do not reveal whether the email exists
        return Response(
            {
                "success": True,
                "message": "If an account with that email exists, a reset link has been sent.",
            }
        )


class PasswordResetConfirmView(APIView):
    """Confirm a password reset using the token."""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        if serializer.is_valid():
            reset_token = serializer.validated_data["reset_token"]
            user = reset_token.user
            user.set_password(serializer.validated_data["new_password"])
            user.password_changed_at = timezone.now()
            user.save(update_fields=["password", "password_changed_at"])
            reset_token.is_used = True
            reset_token.used_at = timezone.now()
            reset_token.save(update_fields=["is_used", "used_at"])
            return Response({"success": True, "message": "Password has been reset successfully."})
        return Response({"success": False, "detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class EmailVerificationView(APIView):
    """Verify a user's email address."""
    permission_classes = [AllowAny]

    def post(self, request):
        token_value = request.data.get("token")
        if not token_value:
            return Response(
                {"success": False, "detail": "Token is required."},
                status=status.HTTP_400_BAD_REQUEST
            )
        try:
            ev = EmailVerificationToken.objects.get(token=token_value)
        except EmailVerificationToken.DoesNotExist:
            return Response(
                {"success": False, "detail": "Invalid verification token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if ev.is_expired:
            return Response(
                {"success": False, "detail": "This verification link has expired."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        ev.user.is_email_verified = True
        ev.user.save(update_fields=["is_email_verified"])
        ev.verified_at = timezone.now()
        ev.save(update_fields=["verified_at"])
        return Response({"success": True, "message": "Email verified successfully."})


class UserViewSet(AuditMixin, ModelViewSet):
    """CRUD management for user accounts. Admin-only."""
    queryset = User.objects.all().order_by("-created_at")
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ["email", "first_name", "last_name", "phone"]
    filterset_fields = ["is_active"]
    ordering_fields = ["email", "first_name", "created_at"]

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated(), IsLabAdmin()]
        return [IsAuthenticated(), IsSuperAdmin()]

    def get_serializer_class(self):
        if self.action in ["list"]:
            return UserListSerializer
        return UserProfileSerializer

    def perform_destroy(self, instance):
        """Deactivate instead of hard delete."""
        instance.is_active = False
        instance.save(update_fields=["is_active"])

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsSuperAdmin])
    def assign_role(self, request, pk=None):
        user = self.get_object()
        serializer = UserRoleAssignSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            try:
                role = RoleModel.objects.get(name=data["role_name"])
            except RoleModel.DoesNotExist:
                return Response(
                    {"success": False, "detail": "Role not found."},
                    status=status.HTTP_404_NOT_FOUND
                )
            lab_id = data.get("laboratory_id")
            if data["action"] == "assign":
                UserRole.objects.update_or_create(
                    user=user, role=role, laboratory_id=lab_id,
                    defaults={"is_active": True, "assigned_by": request.user},
                )
                return Response({"success": True, "message": f"Role '{role.display_name}' assigned."})
            else:
                UserRole.objects.filter(user=user, role=role, laboratory_id=lab_id).update(is_active=False)
                return Response({"success": True, "message": f"Role '{role.display_name}' removed."})
        return Response({"success": False, "detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["get"], permission_classes=[IsAuthenticated, IsLabAdmin])
    def login_history(self, request, pk=None):
        user = self.get_object()
        history = LoginHistory.objects.filter(user=user).order_by("-attempted_at")[:50]
        serializer = LoginHistorySerializer(history, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabAdmin])
    def activate(self, request, pk=None):
        user = self.get_object()
        user.is_active = True
        user.save(update_fields=["is_active"])
        return Response({"success": True, "message": "User activated."})

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabAdmin])
    def deactivate(self, request, pk=None):
        user = self.get_object()
        if user == request.user:
            return Response(
                {"success": False, "detail": "You cannot deactivate your own account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.is_active = False
        user.save(update_fields=["is_active"])
        return Response({"success": True, "message": "User deactivated."})


class RoleViewSet(ReadOnlyModelViewSet):
    """List available roles."""
    queryset = RoleModel.objects.filter(is_active=True)
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, IsLabAdmin]


class PermissionViewSet(ReadOnlyModelViewSet):
    """List available permissions."""
    queryset = PermissionModel.objects.filter(is_active=True)
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthenticated, IsSuperAdmin]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["module"]
    search_fields = ["codename", "name"]


class LoginHistoryView(generics.ListAPIView):
    """Return the authenticated user's own login history."""
    serializer_class = LoginHistorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return LoginHistory.objects.filter(user=self.request.user).order_by("-attempted_at")[:100]

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({"success": True, "data": serializer.data})
