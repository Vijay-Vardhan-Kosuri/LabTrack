"""
Management command to seed default roles, permissions, and role-permission mappings.
Idempotent: safe to run multiple times.
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.constants import ROLE_DEFAULT_PERMISSIONS, Permission, Role
from apps.accounts.models import PermissionModel, RoleModel, RolePermission


class Command(BaseCommand):
    help = "Seed default RBAC roles, permissions, and role-permission mappings."

    @transaction.atomic
    def handle(self, *args, **options):
        perm_map = {}
        for attr, codename in vars(Permission).items():
            if attr.startswith("_") or not isinstance(codename, str):
                continue
            module = codename.split(".")[0]
            name = codename.replace(".", " ").replace("_", " ").title()
            perm, _ = PermissionModel.objects.get_or_create(
                codename=codename,
                defaults={"name": name, "module": module, "is_active": True},
            )
            perm_map[codename] = perm

        for role_name, display_name in Role.CHOICES:
            role, _ = RoleModel.objects.get_or_create(
                name=role_name,
                defaults={
                    "display_name": display_name,
                    "is_system_role": True,
                    "is_active": True,
                    "description": f"System role: {display_name}",
                },
            )
            default_codes = ROLE_DEFAULT_PERMISSIONS.get(role_name, [])
            for codename in default_codes:
                if codename in perm_map:
                    RolePermission.objects.get_or_create(
                        role=role,
                        permission=perm_map[codename],
                        defaults={"is_active": True},
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(perm_map)} permissions and {len(Role.CHOICES)} roles."
            )
        )
