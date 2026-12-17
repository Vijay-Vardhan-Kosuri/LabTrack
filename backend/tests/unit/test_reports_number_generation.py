"""Unit tests for DiagnosticReport number and verification code generation."""
from apps.reports.models import DiagnosticReport


class TestReportIdentifiers:
    def test_generate_report_number_format(self):
        r1 = DiagnosticReport.generate_report_number()
        r2 = DiagnosticReport.generate_report_number()
        assert r1.startswith("RPT-")
        assert r1 != r2

    def test_generate_verification_code_uniqueness(self):
        c1 = DiagnosticReport.generate_verification_code()
        c2 = DiagnosticReport.generate_verification_code()
        assert len(c1) >= 20
        assert c1 != c2
