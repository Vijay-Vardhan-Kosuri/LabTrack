"""Unit tests for Equipment, Calibration, and Maintenance models."""
import datetime
import pytest
from apps.equipment.models import Equipment, EquipmentCalibration, EquipmentMaintenance


@pytest.mark.django_db
class TestEquipmentModels:
    def test_equipment_and_calibration(self, laboratory, technician_user):
        eq = Equipment.objects.create(
            laboratory=laboratory,
            name="Sysmex XN-1000",
            equipment_code="EQ-UNIT-001",
            category="analyzer",
            manufacturer="Sysmex",
            serial_number="SN-10001",
            status="active",
        )
        cal = EquipmentCalibration.objects.create(
            equipment=eq,
            calibration_date=datetime.date.today(),
            next_calibration_date=datetime.date.today() + datetime.timedelta(days=180),
            calibrated_by="Sysmex Field Engineer",
            result="pass",
        )
        assert eq.status == "active"
        assert cal.result == "pass"

    def test_equipment_maintenance_record(self, laboratory, technician_user):
        eq = Equipment.objects.create(
            laboratory=laboratory,
            name="Centrifuge 5424",
            equipment_code="EQ-UNIT-002",
            category="centrifuge",
            manufacturer="Eppendorf",
            serial_number="SN-20002",
            status="under_maintenance",
        )
        maint = EquipmentMaintenance.objects.create(
            equipment=eq,
            maintenance_type="preventive",
            description="Rotor inspection",
            performed_by=technician_user,
        )
        assert maint.equipment == eq
