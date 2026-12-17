"""Unit tests for ResultVersion and ResultReview models."""
import pytest
from apps.results.models import ResultReview, ResultVersion, TestResult
from apps.sample_collection.models import Sample
from apps.test_catalog.models import TestOrderItem
from tests.factories import DiagnosticTestFactory, PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestResultModels:
    def test_result_version_and_review(self, laboratory, technician_user, pathologist_user):
        patient = PatientFactory(laboratory=laboratory)
        test = DiagnosticTestFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        order_item = TestOrderItem.objects.create(
            order=order, item_type="test", test=test, quantity=1, unit_price=test.price
        )
        sample = Sample.objects.create(
            sample_id="SMP-RES-001",
            laboratory=laboratory,
            test_order=order,
            patient=patient,
            sample_type="blood",
            barcode="BC-RES-001",
            status="accepted",
        )
        result = TestResult.objects.create(
            laboratory=laboratory,
            test_order=order,
            test_order_item=order_item,
            test=test,
            sample=sample,
            performed_by=technician_user,
            status="submitted",
            result_value="13.5",
            unit="g/dL",
        )
        ver = ResultVersion.objects.create(
            result=result, version_number=1, result_value="13.5", changed_by=technician_user
        )
        review = ResultReview.objects.create(
            result=result, reviewed_by=pathologist_user, action="approved", comments="Looks good"
        )
        assert ver.version_number == 1
        assert review.action == "approved"
