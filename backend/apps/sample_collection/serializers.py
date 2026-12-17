"""
LabTrack Sample Collection Serializers
"""

from rest_framework import serializers

from .models import Sample, SampleLabel, SampleRejection


class SampleSerializer(serializers.ModelSerializer):
    """Full representation of a Sample."""

    patient_name = serializers.SerializerMethodField(read_only=True)
    collected_by_name = serializers.SerializerMethodField(read_only=True)
    received_by_name = serializers.SerializerMethodField(read_only=True)
    accepted_by_name = serializers.SerializerMethodField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    sample_type_display = serializers.CharField(source="get_sample_type_display", read_only=True)

    class Meta:
        model = Sample
        fields = [
            "id",
            "sample_id",
            "laboratory",
            "test_order",
            "patient",
            "patient_name",
            "requested_test",
            "sample_type",
            "sample_type_display",
            "container_type",
            "volume_ml",
            "status",
            "status_display",
            "priority",
            "collection_location",
            "barcode",
            "qr_code",
            "collected_by",
            "collected_by_name",
            "collected_at",
            "collection_notes",
            "received_by",
            "received_by_name",
            "received_at",
            "accepted_by",
            "accepted_by_name",
            "accepted_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "sample_id",
            "barcode",
            "qr_code",
            "status",
            "created_at",
            "updated_at",
        ]

    def get_patient_name(self, obj):
        return obj.patient.full_name if obj.patient_id else None

    def get_collected_by_name(self, obj):
        return obj.collected_by.full_name if obj.collected_by_id else None

    def get_received_by_name(self, obj):
        return obj.received_by.full_name if obj.received_by_id else None

    def get_accepted_by_name(self, obj):
        return obj.accepted_by.full_name if obj.accepted_by_id else None


class SampleListSerializer(serializers.ModelSerializer):
    """Minimal Sample representation for list views."""

    patient_name = serializers.SerializerMethodField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    sample_type_display = serializers.CharField(source="get_sample_type_display", read_only=True)

    class Meta:
        model = Sample
        fields = [
            "id",
            "sample_id",
            "patient_name",
            "status",
            "status_display",
            "priority",
            "sample_type",
            "sample_type_display",
            "collected_at",
        ]

    def get_patient_name(self, obj):
        return obj.patient.full_name if obj.patient_id else None


class SampleCollectionSerializer(serializers.Serializer):
    """Input for recording a sample collection event."""

    collected_at = serializers.DateTimeField(required=False)
    collection_notes = serializers.CharField(required=False, allow_blank=True, default="")
    volume_ml = serializers.DecimalField(max_digits=6, decimal_places=2, required=False, allow_null=True)
    container_type = serializers.CharField(required=False, allow_blank=True, default="")


class SampleRejectionSerializer(serializers.ModelSerializer):
    """Full representation of a SampleRejection."""

    rejected_by_name = serializers.SerializerMethodField(read_only=True)
    rejection_reason_display = serializers.CharField(source="get_rejection_reason_display", read_only=True)

    class Meta:
        model = SampleRejection
        fields = [
            "id",
            "sample",
            "rejected_by",
            "rejected_by_name",
            "rejection_reason",
            "rejection_reason_display",
            "rejection_notes",
            "rejected_at",
            "recollection_required",
        ]
        read_only_fields = ["id", "rejected_by", "rejected_at"]

    def get_rejected_by_name(self, obj):
        return obj.rejected_by.full_name if obj.rejected_by_id else None


class SampleLabelSerializer(serializers.ModelSerializer):
    """Sample label data."""

    class Meta:
        model = SampleLabel
        fields = [
            "id",
            "sample",
            "barcode_data",
            "label_data",
            "printed_at",
            "printed_by",
            "print_count",
        ]
        read_only_fields = ["id", "sample", "print_count"]
