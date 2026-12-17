"""Unit tests for Sample, SampleLabel, and SampleRejection models."""
import pytest
from apps.sample_collection.models import Sample, SampleLabel, SampleRejection
from tests.factories import PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestSampleCollectionModels:
    def test_sample_creation_and_label(self, laboratory):
        patient = PatientFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        sample = Sample.objects.create(
            sample_id="SMP-UNIT-001",
            laboratory=laboratory,
            test_order=order,
            patient=patient,
            sample_type="blood",
            barcode="BC-UNIT-001",
            status="collection_requested",
        )
        label = SampleLabel.objects.create(
            sample=sample,
            barcode_data="BC-UNIT-001",
            label_data={"sample_id": "SMP-UNIT-001", "barcode": "BC-UNIT-001"},
        )
        assert sample.status == "collection_requested"
        assert label.sample == sample

    def test_sample_rejection_record(self, laboratory, phlebotomist_user):
        patient = PatientFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        sample = Sample.objects.create(
            sample_id="SMP-UNIT-002",
            laboratory=laboratory,
            test_order=order,
            patient=patient,
            sample_type="serum",
            barcode="BC-UNIT-002",
            status="rejected",
        )
        rej = SampleRejection.objects.create(
            sample=sample,
            rejected_by=phlebotomist_user,
            rejection_reason="hemolyzed",
            rejection_notes="Hemolyzed sample",
        )
        assert rej.sample == sample
        assert rej.rejection_reason == "hemolyzed"
