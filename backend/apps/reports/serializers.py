"""
LabTrack Reports Serializers
"""

from rest_framework import serializers

from .models import DiagnosticReport, ReportApproval, ReportResult


class ReportResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportResult
        fields = ["id", "report", "result", "display_order"]
        read_only_fields = ["id"]


class DiagnosticReportSerializer(serializers.ModelSerializer):
    """Full representation of a DiagnosticReport."""

    patient_name = serializers.SerializerMethodField(read_only=True)
    generated_by_name = serializers.SerializerMethodField(read_only=True)
    approved_by_name = serializers.SerializerMethodField(read_only=True)
    released_by_name = serializers.SerializerMethodField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    report_results = ReportResultSerializer(many=True, read_only=True)
    has_pdf = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = DiagnosticReport
        fields = [
            "id",
            "report_number",
            "laboratory",
            "patient",
            "patient_name",
            "test_order",
            "status",
            "status_display",
            "generated_by",
            "generated_by_name",
            "approved_by",
            "approved_by_name",
            "approved_at",
            "released_by",
            "released_by_name",
            "released_at",
            "pathologist_remarks",
            "pdf_file",
            "pdf_generated_at",
            "has_pdf",
            "verification_code",
            "is_critical",
            "report_results",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "report_number",
            "status",
            "approved_by",
            "approved_at",
            "released_by",
            "released_at",
            "pdf_file",
            "pdf_generated_at",
            "verification_code",
            "created_at",
            "updated_at",
        ]

    def get_patient_name(self, obj):
        return obj.patient.full_name if obj.patient_id else None

    def get_generated_by_name(self, obj):
        return obj.generated_by.full_name if obj.generated_by_id else None

    def get_approved_by_name(self, obj):
        return obj.approved_by.full_name if obj.approved_by_id else None

    def get_released_by_name(self, obj):
        return obj.released_by.full_name if obj.released_by_id else None

    def get_has_pdf(self, obj):
        return bool(obj.pdf_file)


class DiagnosticReportListSerializer(serializers.ModelSerializer):
    """Minimal DiagnosticReport for list views."""

    patient_name = serializers.SerializerMethodField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = DiagnosticReport
        fields = [
            "id",
            "report_number",
            "patient_name",
            "status",
            "status_display",
            "is_critical",
            "approved_at",
            "released_at",
            "created_at",
        ]

    def get_patient_name(self, obj):
        return obj.patient.full_name if obj.patient_id else None


class ReportApprovalSerializer(serializers.ModelSerializer):
    """Report approval/rejection record."""

    performed_by_name = serializers.SerializerMethodField(read_only=True)
    action_display = serializers.CharField(source="get_action_display", read_only=True)

    class Meta:
        model = ReportApproval
        fields = [
            "id",
            "report",
            "action",
            "action_display",
            "performed_by",
            "performed_by_name",
            "comments",
            "performed_at",
        ]
        read_only_fields = ["id", "performed_by", "performed_at"]

    def get_performed_by_name(self, obj):
        return obj.performed_by.full_name if obj.performed_by_id else None
