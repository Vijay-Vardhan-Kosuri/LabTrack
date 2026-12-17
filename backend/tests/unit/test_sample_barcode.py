"""Unit tests for Sample barcode uniqueness and status choices."""
import pytest
from django.db import IntegrityError
from apps.sample_collection.models import Sample
from tests.factories import PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestSampleBarcodeUnit:
    def test_duplicate_sample_id_rejected(self, laboratory):
        p = PatientFactory(laboratory=laboratory)
        o = TestOrderFactory(laboratory=laboratory, patient=p)
        Sample.objects.create(
            sample_id="SMP-DUP-001",
            laboratory=laboratory,
            test_order=o,
            patient=p,
            sample_type="blood",
            barcode="BC-DUP-001",
        )
        with pytest.raises(IntegrityError):
            Sample.objects.create(
                sample_id="SMP-DUP-001",
                laboratory=laboratory,
                test_order=o,
                patient=p,
                sample_type="blood",
                barcode="BC-DUP-002",
            )
