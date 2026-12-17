"""Unit tests for SampleTrackingEvent immutability."""
import pytest
from apps.sample_collection.models import Sample
from apps.sample_tracking.models import SampleTrackingEvent
from tests.factories import PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestSampleTrackingModel:
    def test_tracking_event_is_immutable(self, laboratory, phlebotomist_user):
        patient = PatientFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        sample = Sample.objects.create(
            sample_id="SMP-TRK-001",
            laboratory=laboratory,
            test_order=order,
            patient=patient,
            sample_type="blood",
            barcode="BC-TRK-001",
        )
        event = SampleTrackingEvent.objects.create(
            sample=sample,
            event_type="collected",
            from_status="collection_requested",
            to_status="collected",
            performed_by=phlebotomist_user,
            location="Room 2",
        )
        event.location = "Tampered"
        with pytest.raises(ValueError, match="immutable"):
            event.save()
        with pytest.raises(ValueError, match="cannot be deleted"):
            event.delete()
