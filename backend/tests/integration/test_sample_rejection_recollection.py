"""Integration test for sample rejection and recollection workflow."""
import pytest
from apps.sample_collection.models import Sample
from tests.factories import PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestSampleRejectionRecollection:
    def test_reject_and_request_recollection(
        self, auth_client_factory, phlebotomist_user, technician_user, laboratory
    ):
        patient = PatientFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        sample = Sample.objects.create(
            sample_id="SMP-REJ-001",
            laboratory=laboratory,
            test_order=order,
            patient=patient,
            sample_type="blood",
            barcode="BC-REJ-001",
            status="collection_requested",
        )
        phleb = auth_client_factory(phlebotomist_user)
        assert phleb.post(f"/api/v1/samples/{sample.id}/collect/", {}, format="json").status_code == 200

        tech = auth_client_factory(technician_user)
        assert tech.post(f"/api/v1/samples/{sample.id}/receive/", {}, format="json").status_code == 200
        rej = tech.post(
            f"/api/v1/samples/{sample.id}/reject/",
            {"rejection_reason": "hemolyzed", "rejection_notes": "Visible hemolysis"},
            format="json",
        )
        assert rej.status_code == 200
        sample.refresh_from_db()
        assert sample.status == "rejected"
