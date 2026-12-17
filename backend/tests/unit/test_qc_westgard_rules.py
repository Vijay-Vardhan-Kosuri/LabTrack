"""Unit tests for Westgard 1-3s QC validation in QCRecordSerializer."""
import datetime
from decimal import Decimal
import pytest
from apps.quality_control.models import ControlMaterial
from apps.quality_control.serializers import QCRecordSerializer
from tests.factories import DiagnosticTestFactory


@pytest.mark.django_db
class TestQCWestgardRules:
    def test_qc_passes_within_3sd_and_fails_outside_3sd(self, laboratory, technician_user):
        test = DiagnosticTestFactory(laboratory=laboratory)
        material = ControlMaterial.objects.create(
            laboratory=laboratory,
            name="Glucose Control",
            lot_number="LOT-WG-01",
            expiry_date=datetime.date.today() + datetime.timedelta(days=90),
            level="normal",
            target_mean=Decimal("100.00"),
            target_sd=Decimal("2.00"),
            unit="mg/dL",
        )
        ok_ser = QCRecordSerializer(
            data={
                "laboratory": str(laboratory.id),
                "test": str(test.id),
                "control_material": str(material.id),
                "performed_by": str(technician_user.id),
                "observed_value": "104.00",
                "status": "passed",
            }
        )
        assert ok_ser.is_valid(), ok_ser.errors
        assert ok_ser.validated_data["passed"] is True

        fail_ser = QCRecordSerializer(
            data={
                "laboratory": str(laboratory.id),
                "test": str(test.id),
                "control_material": str(material.id),
                "performed_by": str(technician_user.id),
                "observed_value": "110.00",
                "status": "failed",
            }
        )
        assert fail_ser.is_valid(), fail_ser.errors
        assert fail_ser.validated_data["passed"] is False
