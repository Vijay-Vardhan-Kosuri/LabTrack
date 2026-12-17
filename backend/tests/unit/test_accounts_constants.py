"""Unit tests for Role and Permission constants."""
from apps.accounts.constants import ROLE_DEFAULT_PERMISSIONS, Permission, Role


class TestAccountsConstants:
    def test_all_roles_have_default_permission_entry(self):
        for role_code, _ in Role.CHOICES:
            assert role_code in ROLE_DEFAULT_PERMISSIONS

    def test_super_admin_has_all_permissions(self):
        all_perms = [v for k, v in vars(Permission).items() if not k.startswith("_") and isinstance(v, str)]
        assert set(all_perms).issubset(set(ROLE_DEFAULT_PERMISSIONS[Role.SUPER_ADMIN]))

    def test_staff_roles_exclude_super_admin_and_patient(self):
        assert Role.SUPER_ADMIN not in Role.STAFF_ROLES
        assert Role.PATIENT not in Role.STAFF_ROLES
        assert Role.LAB_TECHNICIAN in Role.STAFF_ROLES
