"""Unit tests for SampleRejection choices."""
import pytest
from apps.sample_collection.models import Sample, SampleRejection
from tests.factories import PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestSampleRejectionChoices:
    def test_sample_rejection_display(self, laboratory, phlebotomist_user):
        p = PatientFactory(laboratory=laboratory)
        o = TestOrderFactory(laboratory=laboratory, patient=p)
        s = Sample.objects.create(
            sample_id="SMP-REJ-CH1",
            laboratory=laboratory,
            test_order=o,
            patient=p,
            sample_type="urine",
            barcode="BC-REJ-CH1",
        )
        rej = SampleRejection.objects.create(
            sample=s, rejected_by=phlebotomist_user, rejection_reason="mislabeled"
        )
        assert "Mislabeled" in str(rej)
