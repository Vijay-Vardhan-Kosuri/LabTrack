"""API tests for Quality Control endpoints."""
import datetime
from decimal import Decimal
import pytest
from apps.quality_control.models import ControlMaterial
from tests.factories import DiagnosticTestFactory


@pytest.mark.django_db
class TestQualityControlAPI:
    def test_technician_logs_qc_record(self, auth_client_factory, technician_user, laboratory):
        client = auth_client_factory(technician_user)
        test = DiagnosticTestFactory(laboratory=laboratory)
        material = ControlMaterial.objects.create(
            laboratory=laboratory,
            name="QC Control Serum",
            lot_number="LOT-API-01",
            expiry_date=datetime.date.today() + datetime.timedelta(days=90),
            level="normal",
            target_mean=Decimal("100.00"),
            target_sd=Decimal("3.00"),
            unit="mg/dL",
        )
        resp = client.post(
            "/api/v1/quality-control/records/",
            {
                "laboratory": str(laboratory.id),
                "test": str(test.id),
                "control_material": str(material.id),
                "performed_by": str(technician_user.id),
                "observed_value": "101.00",
                "passed": True,
                "status": "passed",
            },
            format="json",
        )
        assert resp.status_code in (200, 201)
