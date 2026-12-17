"""API tests for Test Catalog and Test Orders."""
import pytest
from tests.factories import DiagnosticTestFactory, PatientFactory


@pytest.mark.django_db
class TestCatalogAPI:
    def test_list_tests_and_create_order(self, auth_client_factory, receptionist_user, laboratory):
        client = auth_client_factory(receptionist_user)
        patient = PatientFactory(laboratory=laboratory)
        test = DiagnosticTestFactory(laboratory=laboratory, code="CBC-API", name="CBC")

        tests_resp = client.get("/api/v1/test-catalog/tests/")
        assert tests_resp.status_code == 200

        order_resp = client.post(
            "/api/v1/test-catalog/orders/",
            {
                "laboratory": str(laboratory.id),
                "patient": str(patient.id),
                "priority": "routine",
                "items": [{"item_type": "test", "test_id": str(test.id), "quantity": 1}],
            },
            format="json",
        )
        assert order_resp.status_code == 201
