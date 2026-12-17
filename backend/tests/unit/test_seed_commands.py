"""Unit tests for management commands (seed_rbac, seed_demo_data)."""
import pytest
from django.core.management import call_command
from apps.accounts.models import RoleModel, User
from apps.laboratory.models import Laboratory
from apps.test_catalog.models import DiagnosticTest


@pytest.mark.django_db
class TestManagementCommands:
    def test_seed_rbac_is_idempotent(self):
        call_command("seed_rbac")
        count_before = RoleModel.objects.count()
        call_command("seed_rbac")
        assert RoleModel.objects.count() == count_before

    def test_seed_demo_data_creates_expected_records(self):
        call_command("seed_demo_data")
        assert Laboratory.objects.filter(code="LAB-MAIN").exists()
        assert User.objects.filter(email="superadmin@labtrack.local").exists()
        assert DiagnosticTest.objects.filter(code="CBC").exists()
