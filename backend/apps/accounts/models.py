"""
LabTrack Accounts Models
Custom User, Role, Permission, and Laboratory Membership models.
"""
import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.utils import timezone
from apps.core.models import UUIDTimestampedModel
from .constants import Role, Permission, ROLE_DEFAULT_PERMISSIONS


class UserManager(BaseUserManager):
    """Custom manager for the LabTrack User model."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin, UUIDTimestampedModel):
    """
    LabTrack custom user model.
    Authenticates by email instead of username.
    """
    email = models.EmailField(unique=True, db_index=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True)
    profile_photo = models.ImageField(upload_to="profiles/", null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)

    # Security tracking
    failed_login_attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    password_changed_at = models.DateTimeField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        db_table = "accounts_users"
        indexes = [
            models.Index(fields=["email"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return f"{self.full_name} <{self.email}>"

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    def has_role(self, role_name: str) -> bool:
        """Check if user has a specific role."""
        return self.user_roles.filter(role__name=role_name, is_active=True).exists()

    def has_any_role(self, role_names: list) -> bool:
        """Check if user has any of the given roles."""
        return self.user_roles.filter(role__name__in=role_names, is_active=True).exists()

    def get_roles(self):
        """Return all active role names for this user."""
        return list(self.user_roles.filter(is_active=True).values_list("role__name", flat=True))

    def has_permission(self, permission_codename: str) -> bool:
        """Check if user has a specific permission through any of their roles."""
        if self.has_role(Role.SUPER_ADMIN):
            return True
        return self.user_roles.filter(
            is_active=True,
            role__role_permissions__permission__codename=permission_codename,
            role__role_permissions__is_active=True,
        ).exists()

    @property
    def is_locked(self) -> bool:
        if self.locked_until and self.locked_until > timezone.now():
            return True
        return False

    def increment_failed_login(self):
        from django.conf import settings
        self.failed_login_attempts += 1
        limit = settings.LOGIN_ATTEMPTS_LIMIT
        lockout_duration = settings.LOGIN_LOCKOUT_DURATION
        if self.failed_login_attempts >= limit:
            self.locked_until = timezone.now() + timezone.timedelta(seconds=lockout_duration)
        self.save(update_fields=["failed_login_attempts", "locked_until"])

    def reset_failed_login(self):
        self.failed_login_attempts = 0
        self.locked_until = None
        self.save(update_fields=["failed_login_attempts", "locked_until"])


class RoleModel(UUIDTimestampedModel):
    """Defines a named role within the system."""
    name = models.CharField(max_length=50, unique=True, choices=Role.CHOICES)
    display_name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_system_role = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "accounts_roles"

    def __str__(self):
        return self.display_name


class PermissionModel(UUIDTimestampedModel):
    """Defines a granular permission."""
    codename = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    module = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "accounts_permissions"

    def __str__(self):
        return f"{self.module}.{self.codename}"


class RolePermission(UUIDTimestampedModel):
    """Maps permissions to roles."""
    role = models.ForeignKey(RoleModel, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(PermissionModel, on_delete=models.CASCADE, related_name="role_permissions")
    is_active = models.BooleanField(default=True)
    granted_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL, related_name="granted_permissions"
    )

    class Meta:
        db_table = "accounts_role_permissions"
        unique_together = [("role", "permission")]

    def __str__(self):
        return f"{self.role.name} -> {self.permission.codename}"


class UserRole(UUIDTimestampedModel):
    """Maps users to roles, optionally scoped to a laboratory."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_roles")
    role = models.ForeignKey(RoleModel, on_delete=models.CASCADE, related_name="user_roles")
    laboratory = models.ForeignKey(
        "laboratory.Laboratory",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="staff_roles",
    )
    is_active = models.BooleanField(default=True)
    assigned_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL, related_name="assigned_roles"
    )
    assigned_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "accounts_user_roles"
        unique_together = [("user", "role", "laboratory")]
        indexes = [
            models.Index(fields=["user", "is_active"]),
        ]

    def __str__(self):
        return f"{self.user.email} -> {self.role.name}"


class LoginHistory(UUIDTimestampedModel):
    """Records every login attempt."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="login_history")
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    was_successful = models.BooleanField()
    failure_reason = models.CharField(max_length=100, blank=True)
    attempted_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "accounts_login_history"
        indexes = [
            models.Index(fields=["user", "-attempted_at"]),
        ]


class PasswordResetToken(UUIDTimestampedModel):
    """Tracks password reset tokens."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="password_reset_tokens")
    token = models.CharField(max_length=128, unique=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    is_used = models.BooleanField(default=False)

    class Meta:
        db_table = "accounts_password_reset_tokens"

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at

    @property
    def is_valid(self):
        return not self.is_used and not self.is_expired


class EmailVerificationToken(UUIDTimestampedModel):
    """Tracks email verification tokens."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="email_verification")
    token = models.CharField(max_length=128, unique=True)
    expires_at = models.DateTimeField()
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "accounts_email_verification_tokens"

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at
