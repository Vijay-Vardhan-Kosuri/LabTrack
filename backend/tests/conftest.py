"""
Global pytest fixtures for LabTrack backend test suite.
"""
import pytest
from django.core.management import call_command
from rest_framework.test import APIClient

from apps.accounts.constants import Role
from apps.accounts.models import RoleModel, User, UserRole
from apps.laboratory.models import Laboratory, LaboratoryMembership


@pytest.fixture(autouse=True)
def _seed_rbac_roles(db):
    """Ensure all system RBAC roles and permissions exist in every test DB."""
    call_command("seed_rbac")


@pytest.fixture
def laboratory(db):
    """Create a primary test laboratory."""
    return Laboratory.objects.create(
        name="Central Test Laboratory",
        code="LAB-TEST-01",
        email="lab01@labtrack.test",
        phone="+91-9800000001",
        address_line1="123 Lab Street",
        city="Bengaluru",
        state="Karnataka",
        pincode="560001",
        is_active=True,
    )


@pytest.fixture
def second_laboratory(db):
    """Create a secondary laboratory for multi-lab isolation tests."""
    return Laboratory.objects.create(
        name="Branch Test Laboratory",
        code="LAB-TEST-02",
        email="lab02@labtrack.test",
        phone="+91-9800000002",
        address_line1="456 Branch Avenue",
        city="Mumbai",
        state="Maharashtra",
        pincode="400001",
        is_active=True,
    )


def create_user_with_role(email, role_name, laboratory=None, password="TestPassword@123!"):
    """Helper to create an active user with a specific role and optional lab membership."""
    user = User.objects.create_user(
        email=email,
        password=password,
        first_name=role_name.replace("_", " ").title().split()[0],
        last_name="User",
        is_active=True,
        is_email_verified=True,
        is_staff=(role_name == Role.SUPER_ADMIN),
        is_superuser=(role_name == Role.SUPER_ADMIN),
    )
    role = RoleModel.objects.get(name=role_name)
    UserRole.objects.create(
        user=user,
        role=role,
        laboratory=None if role_name == Role.SUPER_ADMIN else laboratory,
        is_active=True,
    )
    if laboratory and role_name != Role.SUPER_ADMIN:
        LaboratoryMembership.objects.create(user=user, laboratory=laboratory, is_active=True)
    return user


@pytest.fixture
def super_admin_user(db):
    return create_user_with_role("superadmin@labtrack.test", Role.SUPER_ADMIN)


@pytest.fixture
def lab_admin_user(db, laboratory):
    return create_user_with_role("labadmin@labtrack.test", Role.LAB_ADMIN, laboratory)


@pytest.fixture
def receptionist_user(db, laboratory):
    return create_user_with_role("receptionist@labtrack.test", Role.RECEPTIONIST, laboratory)


@pytest.fixture
def phlebotomist_user(db, laboratory):
    return create_user_with_role("phlebotomist@labtrack.test", Role.PHLEBOTOMIST, laboratory)


@pytest.fixture
def technician_user(db, laboratory):
    return create_user_with_role("technician@labtrack.test", Role.LAB_TECHNICIAN, laboratory)


@pytest.fixture
def pathologist_user(db, laboratory):
    return create_user_with_role("pathologist@labtrack.test", Role.PATHOLOGIST, laboratory)


@pytest.fixture
def accountant_user(db, laboratory):
    return create_user_with_role("accountant@labtrack.test", Role.ACCOUNTANT, laboratory)


@pytest.fixture
def inventory_manager_user(db, laboratory):
    return create_user_with_role("inventory@labtrack.test", Role.INVENTORY_MANAGER, laboratory)


@pytest.fixture
def patient_user(db, laboratory):
    return create_user_with_role("patient@labtrack.test", Role.PATIENT, laboratory)


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client_factory():
    """Return a factory function that produces an authenticated APIClient for any user."""
    def _make(user):
        client = APIClient()
        client.force_authenticate(user=user)
        return client
    return _make
