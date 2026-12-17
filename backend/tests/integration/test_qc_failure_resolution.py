"""Integration test for QC failure resolution workflow."""
import datetime
from decimal import Decimal
import pytest
from apps.quality_control.models import ControlMaterial, QCRecord
from tests.factories import DiagnosticTestFactory


@pytest.mark.django_db
class TestQCFailureResolution:
    def test_qc_failure_and_corrective_action(self, auth_client_factory, technician_user, laboratory):
        test = DiagnosticTestFactory(laboratory=laboratory)
        material = ControlMaterial.objects.create(
            laboratory=laboratory,
            name="High Control",
            lot_number="LOT-QC-FAIL",
            expiry_date=datetime.date.today() + datetime.timedelta(days=60),
            level="high",
            target_mean=Decimal("200.00"),
            target_sd=Decimal("5.00"),
        )
        rec = QCRecord.objects.create(
            laboratory=laboratory,
            test=test,
            control_material=material,
            performed_by=technician_user,
            observed_value=Decimal("230.00"),
            passed=False,
            status="failed",
        )
        rec.corrective_action = "Recalibrated analyzer and repeated QC."
        rec.save(update_fields=["corrective_action"])
        rec.refresh_from_db()
        assert "Recalibrated" in rec.corrective_action
