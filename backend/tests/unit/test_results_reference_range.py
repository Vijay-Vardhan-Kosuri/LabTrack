"""Unit tests for Result reference range evaluation helper."""
from decimal import Decimal
import pytest
from apps.results.models import TestResult
from apps.results.views import _check_reference_range
from apps.sample_collection.models import Sample
from apps.test_catalog.models import TestOrderItem
from tests.factories import DiagnosticTestFactory, PatientFactory, ReferenceRangeFactory, TestOrderFactory


@pytest.mark.django_db
class TestResultReferenceRangeEval:
    def test_evaluates_normal_high_and_critical_high(self, laboratory, technician_user):
        patient = PatientFactory(laboratory=laboratory, gender="female")
        test = DiagnosticTestFactory(laboratory=laboratory)
        ReferenceRangeFactory(
            test=test,
            gender="all",
            age_min_years=0,
            age_max_years=120,
            normal_min=Decimal("70.00"),
            normal_max=Decimal("100.00"),
            critical_high=Decimal("250.00"),
        )
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        item = TestOrderItem.objects.create(
            order=order, item_type="test", test=test, quantity=1, unit_price=test.price
        )
        sample = Sample.objects.create(
            sample_id="SMP-RR-01",
            laboratory=laboratory,
            test_order=order,
            patient=patient,
            sample_type="blood",
            barcode="BC-RR-01",
        )
        result = TestResult.objects.create(
            laboratory=laboratory,
            test_order=order,
            test_order_item=item,
            test=test,
            sample=sample,
            performed_by=technician_user,
            result_numeric=Decimal("85.00"),
        )
        _check_reference_range(result)
        assert result.is_abnormal is False
        assert result.abnormality_indicator == "normal"

        result.result_numeric = Decimal("300.00")
        _check_reference_range(result)
        assert result.is_abnormal is True
        assert result.is_critical is True
        assert result.abnormality_indicator == "critical_high"
