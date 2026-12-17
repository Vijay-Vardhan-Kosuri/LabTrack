"""
LabTrack Accounts Django Admin
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import LoginHistory, PermissionModel, RoleModel, User, UserRole


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ["email", "full_name", "is_active", "is_staff", "last_login", "created_at"]
    list_filter = ["is_active", "is_staff", "is_email_verified"]
    search_fields = ["email", "first_name", "last_name"]
    ordering = ["-created_at"]
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal Info", {"fields": ("first_name", "last_name", "phone", "profile_photo")}),
        ("Status", {"fields": ("is_active", "is_staff", "is_superuser", "is_email_verified")}),
        ("Security", {"fields": ("failed_login_attempts", "locked_until", "last_login_ip", "password_changed_at")}),
        ("Timestamps", {"fields": ("last_login", "created_at", "updated_at")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "first_name", "last_name", "password1", "password2"),
            },
        ),
    )
    readonly_fields = ["created_at", "updated_at", "last_login"]


@admin.register(RoleModel)
class RoleAdmin(admin.ModelAdmin):
    list_display = ["name", "display_name", "is_system_role", "is_active"]
    list_filter = ["is_active", "is_system_role"]


@admin.register(PermissionModel)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ["codename", "name", "module", "is_active"]
    list_filter = ["module", "is_active"]
    search_fields = ["codename", "name"]


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ["user", "role", "laboratory", "is_active", "assigned_at"]
    list_filter = ["is_active", "role"]
    search_fields = ["user__email", "role__name"]


@admin.register(LoginHistory)
class LoginHistoryAdmin(admin.ModelAdmin):
    list_display = ["user", "ip_address", "was_successful", "attempted_at"]
    list_filter = ["was_successful"]
    search_fields = ["user__email", "ip_address"]
    readonly_fields = ["user", "ip_address", "user_agent", "was_successful", "failure_reason", "attempted_at"]
