"""API tests for Sample Collection and Tracking lifecycle."""
import pytest
from apps.sample_collection.models import Sample
from tests.factories import PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestSamplesAPI:
    def test_sample_collect_receive_accept_flow(
        self, auth_client_factory, phlebotomist_user, technician_user, laboratory
    ):
        patient = PatientFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        sample = Sample.objects.create(
            sample_id="SMP-API-001",
            laboratory=laboratory,
            test_order=order,
            patient=patient,
            sample_type="blood",
            barcode="BC-API-001",
            status="collection_requested",
        )

        phleb_client = auth_client_factory(phlebotomist_user)
        c_resp = phleb_client.post(
            f"/api/v1/samples/{sample.id}/collect/",
            {"collection_location": "Room 1"},
            format="json",
        )
        assert c_resp.status_code == 200

        tech_client = auth_client_factory(technician_user)
        r_resp = tech_client.post(f"/api/v1/samples/{sample.id}/receive/", {}, format="json")
        assert r_resp.status_code == 200

        a_resp = tech_client.post(f"/api/v1/samples/{sample.id}/accept/", {}, format="json")
        assert a_resp.status_code == 200
        sample.refresh_from_db()
        assert sample.status == "accepted"
