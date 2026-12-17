"""
LabTrack Accounts Serializers
"""
from django.contrib.auth import authenticate
from django.utils import timezone
from datetime import timedelta
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, RoleModel, PermissionModel, UserRole, LoginHistory, PasswordResetToken
from .constants import Role
from apps.core.utils import generate_verification_token


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for creating a new user account."""
    password = serializers.CharField(write_only=True, min_length=10)
    confirm_password = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=Role.CHOICES, write_only=True, required=False)

    class Meta:
        model = User
        fields = [
            "email", "first_name", "last_name", "phone",
            "password", "confirm_password", "role"
        ]

    def validate(self, data):
        if data["password"] != data.pop("confirm_password"):
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        return data

    def create(self, validated_data):
        role_name = validated_data.pop("role", Role.PATIENT)
        user = User.objects.create_user(**validated_data)
        try:
            role = RoleModel.objects.get(name=role_name)
            UserRole.objects.create(user=user, role=role)
        except RoleModel.DoesNotExist:
            pass
        return user


class LoginSerializer(serializers.Serializer):
    """Serializer for user login."""
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get("email", "").lower().strip()
        password = data.get("password")
        request = self.context.get("request")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({"email": "Invalid credentials."})

        if user.is_locked:
            raise serializers.ValidationError(
                {"email": "Account is temporarily locked due to multiple failed login attempts. Try again later."}
            )

        if not user.is_active:
            raise serializers.ValidationError({"email": "This account has been deactivated."})

        authenticated_user = authenticate(request=request, username=email, password=password)
        if not authenticated_user:
            user.increment_failed_login()
            # Record failed login
            if request:
                LoginHistory.objects.create(
                    user=user,
                    ip_address=self._get_client_ip(request),
                    user_agent=request.META.get("HTTP_USER_AGENT", ""),
                    was_successful=False,
                    failure_reason="invalid_password",
                )
            raise serializers.ValidationError({"password": "Invalid credentials."})

        # Successful authentication
        authenticated_user.reset_failed_login()
        if request:
            ip = self._get_client_ip(request)
            authenticated_user.last_login_ip = ip
            authenticated_user.save(update_fields=["last_login_ip"])
            LoginHistory.objects.create(
                user=authenticated_user,
                ip_address=ip,
                user_agent=request.META.get("HTTP_USER_AGENT", ""),
                was_successful=True,
            )

        data["user"] = authenticated_user
        return data

    @staticmethod
    def _get_client_ip(request):
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR", "0.0.0.0")


class UserProfileSerializer(serializers.ModelSerializer):
    """Read serializer for user profile data."""
    full_name = serializers.CharField(read_only=True)
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id", "email", "first_name", "last_name", "full_name",
            "phone", "profile_photo", "is_active", "is_email_verified",
            "last_login", "created_at", "roles", "permissions",
        ]
        read_only_fields = ["id", "email", "created_at", "last_login", "is_email_verified"]

    def get_roles(self, obj):
        return obj.get_roles()

    def get_permissions(self, obj):
        if obj.has_role(Role.SUPER_ADMIN):
            return ["*"]
        perms = set()
        for user_role in obj.user_roles.filter(is_active=True).select_related(
            "role"
        ).prefetch_related("role__role_permissions__permission"):
            for rp in user_role.role.role_permissions.filter(is_active=True).select_related("permission"):
                perms.add(rp.permission.codename)
        return list(perms)


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile."""

    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone", "profile_photo"]


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password change."""
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=10)
    confirm_new_password = serializers.CharField(write_only=True)

    def validate(self, data):
        if data["new_password"] != data["confirm_new_password"]:
            raise serializers.ValidationError({"confirm_new_password": "Passwords do not match."})
        return data

    def validate_current_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value


class PasswordResetRequestSerializer(serializers.Serializer):
    """Request a password reset email."""
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Confirm a password reset with token."""
    token = serializers.CharField()
    new_password = serializers.CharField(min_length=10)
    confirm_password = serializers.CharField()

    def validate(self, data):
        if data["new_password"] != data["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        try:
            reset_token = PasswordResetToken.objects.get(token=data["token"])
        except PasswordResetToken.DoesNotExist:
            raise serializers.ValidationError({"token": "Invalid or expired reset token."})
        if not reset_token.is_valid:
            raise serializers.ValidationError({"token": "This reset token has expired or already been used."})
        data["reset_token"] = reset_token
        return data


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoleModel
        fields = ["id", "name", "display_name", "description", "is_active", "created_at"]


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PermissionModel
        fields = ["id", "codename", "name", "description", "module", "is_active"]


class UserRoleAssignSerializer(serializers.Serializer):
    """Assign or remove a role from a user."""
    user_id = serializers.UUIDField()
    role_name = serializers.ChoiceField(choices=Role.CHOICES)
    laboratory_id = serializers.UUIDField(required=False, allow_null=True)
    action = serializers.ChoiceField(choices=["assign", "remove"])


class UserListSerializer(serializers.ModelSerializer):
    """Minimal user serializer for list views."""
    full_name = serializers.CharField(read_only=True)
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "email", "full_name", "phone", "is_active", "last_login", "roles"]

    def get_roles(self, obj):
        return obj.get_roles()


class LoginHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginHistory
        fields = ["id", "ip_address", "user_agent", "was_successful", "failure_reason", "attempted_at"]
