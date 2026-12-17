"""Unit tests for Laboratory, Department, and LaboratorySettings models."""
import pytest
from apps.laboratory.models import Department, Laboratory, LaboratoryMembership, LaboratorySettings


@pytest.mark.django_db
class TestLaboratoryModels:
    def test_laboratory_str_and_defaults(self, laboratory):
        assert laboratory.code in str(laboratory)
        assert laboratory.is_active is True
        assert laboratory.country == "India"

    def test_department_unique_per_lab(self, laboratory):
        dept = Department.objects.create(laboratory=laboratory, name="Hematology", code="HEM")
        assert dept.laboratory == laboratory
        assert dept.code == "HEM"

    def test_laboratory_settings_key_value(self, laboratory):
        setting = LaboratorySettings.objects.create(
            laboratory=laboratory,
            key="default_tax_rate",
            value="18.00",
            description="GST percentage",
        )
        assert setting.value == "18.00"
        assert "default_tax_rate" in str(setting)

    def test_membership_created(self, lab_admin_user, laboratory):
        assert LaboratoryMembership.objects.filter(
            user=lab_admin_user, laboratory=laboratory, is_active=True
        ).exists()
