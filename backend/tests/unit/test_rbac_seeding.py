"""Unit tests for RBAC role and permission seeding."""
import pytest
from apps.accounts.constants import Role, Permission
from apps.accounts.models import RoleModel, PermissionModel, RolePermission


@pytest.mark.django_db
class TestRBACSeeding:
    def test_all_nine_roles_exist(self):
        expected = {code for code, _ in Role.CHOICES}
        actual = set(RoleModel.objects.values_list("name", flat=True))
        assert expected == actual

    def test_permissions_seeded(self):
        assert PermissionModel.objects.count() >= 40
        assert PermissionModel.objects.filter(codename=Permission.PATIENT_VIEW).exists()
        assert PermissionModel.objects.filter(codename=Permission.REPORT_APPROVE).exists()

    def test_pathologist_has_report_approve_but_not_role_manage(self):
        path_role = RoleModel.objects.get(name=Role.PATHOLOGIST)
        codenames = set(
            RolePermission.objects.filter(role=path_role, is_active=True)
            .values_list("permission__codename", flat=True)
        )
        assert Permission.REPORT_APPROVE in codenames
        assert Permission.ROLE_MANAGE not in codenames
