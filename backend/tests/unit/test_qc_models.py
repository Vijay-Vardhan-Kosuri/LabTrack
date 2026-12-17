"""Unit tests for Quality Control models."""
import datetime
from decimal import Decimal
import pytest
from apps.quality_control.models import ControlMaterial, QCRecord
from tests.factories import DiagnosticTestFactory


@pytest.mark.django_db
class TestQualityControlModels:
    def test_qc_record_creation(self, laboratory, technician_user):
        test = DiagnosticTestFactory(laboratory=laboratory)
        material = ControlMaterial.objects.create(
            laboratory=laboratory,
            name="Normal Control Level 1",
            lot_number="LOT-QC-01",
            expiry_date=datetime.date.today() + datetime.timedelta(days=180),
            level="normal",
            target_mean=Decimal("90.00"),
            target_sd=Decimal("2.50"),
            unit="mg/dL",
        )
        record = QCRecord.objects.create(
            laboratory=laboratory,
            test=test,
            control_material=material,
            observed_value=Decimal("91.20"),
            passed=True,
            status="passed",
            performed_by=technician_user,
        )
        assert record.status == "passed"
        assert record.passed is True
