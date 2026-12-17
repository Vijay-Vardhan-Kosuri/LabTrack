"""Unit tests for Core permission classes."""
from unittest.mock import MagicMock
from apps.accounts.constants import Role
from apps.core.permissions import (
    IsAccountant,
    IsInventoryManager,
    IsLabAdmin,
    IsLabStaff,
    IsLabTechnician,
    IsPathologist,
    IsPatient,
    IsPhlebotomist,
    IsReceptionist,
    IsSuperAdmin,
)


def _mock_request(roles):
    req = MagicMock()
    req.user.is_authenticated = True
    req.user.has_role = lambda r: r in roles
    req.user.has_any_role = lambda rs: any(r in roles for r in rs)
    return req


class TestCorePermissionClasses:
    def test_super_admin_permission(self):
        assert IsSuperAdmin().has_permission(_mock_request([Role.SUPER_ADMIN]), None)
        assert not IsSuperAdmin().has_permission(_mock_request([Role.LAB_ADMIN]), None)

    def test_role_hierarchy_permissions(self):
        assert IsLabAdmin().has_permission(_mock_request([Role.LAB_ADMIN]), None)
        assert IsReceptionist().has_permission(_mock_request([Role.RECEPTIONIST]), None)
        assert IsPhlebotomist().has_permission(_mock_request([Role.PHLEBOTOMIST]), None)
        assert IsLabTechnician().has_permission(_mock_request([Role.LAB_TECHNICIAN]), None)
        assert IsPathologist().has_permission(_mock_request([Role.PATHOLOGIST]), None)
        assert IsAccountant().has_permission(_mock_request([Role.ACCOUNTANT]), None)
        assert IsInventoryManager().has_permission(_mock_request([Role.INVENTORY_MANAGER]), None)
        assert IsPatient().has_permission(_mock_request([Role.PATIENT]), None)
        assert IsLabStaff().has_permission(_mock_request([Role.PATHOLOGIST]), None)
        assert not IsLabStaff().has_permission(_mock_request([Role.PATIENT]), None)
