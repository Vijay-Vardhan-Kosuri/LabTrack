"""
LabTrack Results Serializers
"""

from rest_framework import serializers

from .models import ResultReview, ResultVersion, TestResult


class TestResultSerializer(serializers.ModelSerializer):
    """Full representation of a TestResult."""

    performed_by_name = serializers.SerializerMethodField(read_only=True)
    approved_by_name = serializers.SerializerMethodField(read_only=True)
    test_name = serializers.SerializerMethodField(read_only=True)
    patient_name = serializers.SerializerMethodField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = TestResult
        fields = [
            "id",
            "laboratory",
            "test_order",
            "test_order_item",
            "test",
            "test_name",
            "sample",
            "performed_by",
            "performed_by_name",
            "status",
            "status_display",
            "result_value",
            "result_numeric",
            "unit",
            "reference_range_display",
            "is_abnormal",
            "is_critical",
            "abnormality_indicator",
            "technician_remarks",
            "rejection_reason",
            "equipment_used",
            "entered_at",
            "submitted_at",
            "approved_at",
            "approved_by",
            "approved_by_name",
            "patient_name",
            "version",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "status",
            "is_abnormal",
            "is_critical",
            "abnormality_indicator",
            "entered_at",
            "submitted_at",
            "approved_at",
            "version",
            "created_at",
            "updated_at",
        ]

    def get_performed_by_name(self, obj):
        return obj.performed_by.full_name if obj.performed_by_id else None

    def get_approved_by_name(self, obj):
        return obj.approved_by.full_name if obj.approved_by_id else None

    def get_test_name(self, obj):
        return obj.test.name if obj.test_id else None

    def get_patient_name(self, obj):
        try:
            return obj.test_order.patient.full_name
        except AttributeError:
            return None


class TestResultListSerializer(serializers.ModelSerializer):
    """Minimal TestResult representation for list views."""

    test_name = serializers.SerializerMethodField(read_only=True)
    patient_name = serializers.SerializerMethodField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = TestResult
        fields = [
            "id",
            "test_name",
            "patient_name",
            "status",
            "status_display",
            "is_abnormal",
            "is_critical",
            "result_value",
            "unit",
            "entered_at",
            "approved_at",
        ]

    def get_test_name(self, obj):
        return obj.test.name if obj.test_id else None

    def get_patient_name(self, obj):
        try:
            return obj.test_order.patient.full_name
        except AttributeError:
            return None


class ResultVersionSerializer(serializers.ModelSerializer):
    """Audit trail entry for a result change."""

    changed_by_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ResultVersion
        fields = [
            "id",
            "result",
            "version_number",
            "result_value",
            "result_numeric",
            "changed_by",
            "changed_by_name",
            "changed_at",
            "change_reason",
        ]
        read_only_fields = fields

    def get_changed_by_name(self, obj):
        return obj.changed_by.full_name if obj.changed_by_id else None


class ResultReviewSerializer(serializers.ModelSerializer):
    """Pathologist review record."""

    reviewed_by_name = serializers.SerializerMethodField(read_only=True)
    action_display = serializers.CharField(source="get_action_display", read_only=True)

    class Meta:
        model = ResultReview
        fields = [
            "id",
            "result",
            "reviewed_by",
            "reviewed_by_name",
            "action",
            "action_display",
            "comments",
            "reviewed_at",
        ]
        read_only_fields = ["id", "reviewed_by", "reviewed_at"]

    def get_reviewed_by_name(self, obj):
        return obj.reviewed_by.full_name if obj.reviewed_by_id else None
