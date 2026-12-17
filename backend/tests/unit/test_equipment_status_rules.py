"""Unit tests for Equipment status choices."""
import pytest
from apps.equipment.models import Equipment


@pytest.mark.django_db
class TestEquipmentStatusUnit:
    def test_equipment_status_transitions(self, laboratory):
        eq = Equipment.objects.create(
            laboratory=laboratory,
            name="Biochemistry Analyzer",
            equipment_code="EQ-ST-001",
            category="analyzer",
            manufacturer="Beckman",
            serial_number="SN-BC-01",
            status=Equipment.STATUS_ACTIVE,
        )
        assert eq.status == "active"
        eq.status = Equipment.STATUS_MAINTENANCE
        eq.save()
        eq.refresh_from_db()
        assert eq.status == "under_maintenance"
