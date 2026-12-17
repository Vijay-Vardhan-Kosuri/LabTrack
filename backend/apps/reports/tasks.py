"""
LabTrack Reports Celery Tasks
PDF generation for diagnostic reports using WeasyPrint or ReportLab fallback.
"""

import io
import logging
import os

from django.conf import settings
from django.utils import timezone

from config.celery import app as celery_app

logger = logging.getLogger("apps.reports")


def _build_report_html(report):
    """Build an HTML string for the diagnostic report."""
    results_rows = ""
    for rr in report.report_results.select_related("result__test").order_by("display_order"):
        result = rr.result
        abnormal_flag = " [ABNORMAL]" if result.is_abnormal else ""
        critical_flag = " [CRITICAL]" if result.is_critical else ""
        results_rows += f"""
        <tr>
            <td>{result.test.name}</td>
            <td>{result.result_value}{abnormal_flag}{critical_flag}</td>
            <td>{result.unit}</td>
            <td>{result.reference_range_display}</td>
            <td>{result.technician_remarks}</td>
        </tr>
        """

    pathologist_name = report.approved_by.full_name if report.approved_by else ""
    report_date = (report.released_at or report.approved_at or report.created_at).strftime("%d %b %Y %H:%M")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Diagnostic Report {report.report_number}</title>
<style>
  body {{ font-family: Arial, sans-serif; font-size: 12px; margin: 30px; color: #222; }}
  h1 {{ font-size: 20px; text-align: center; color: #1a3c5e; }}
  .header {{ text-align: center; margin-bottom: 20px; }}
  .meta-table, .results-table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
  .meta-table td {{ padding: 4px 8px; vertical-align: top; }}
  .meta-table td:first-child {{ font-weight: bold; width: 180px; }}
  .results-table th {{ background: #1a3c5e; color: white; padding: 6px 10px; text-align: left; }}
  .results-table td {{ padding: 5px 10px; border-bottom: 1px solid #ddd; }}
  .results-table tr:nth-child(even) {{ background: #f7f9fc; }}
  .footer {{ margin-top: 40px; border-top: 1px solid #ccc; padding-top: 10px; font-size: 10px; color: #666; }}
  .signature {{ margin-top: 30px; }}
</style>
</head>
<body>
<div class="header">
  <h1>{report.laboratory.name}</h1>
  <p>{report.laboratory.address_line1}, {report.laboratory.city}</p>
  <p>Phone: {report.laboratory.phone} | Email: {report.laboratory.email}</p>
</div>
<h2 style="text-align:center;">Diagnostic Report</h2>
<table class="meta-table">
  <tr><td>Report Number</td><td>{report.report_number}</td></tr>
  <tr><td>Patient Name</td><td>{report.patient.full_name}</td></tr>
  <tr><td>Patient ID</td><td>{report.patient.patient_id}</td></tr>
  <tr><td>Order ID</td><td>{report.test_order.order_id}</td></tr>
  <tr><td>Report Date</td><td>{report_date}</td></tr>
  <tr><td>Verification Code</td><td>{report.verification_code}</td></tr>
</table>
<h3>Test Results</h3>
<table class="results-table">
  <thead>
    <tr><th>Test</th><th>Result</th><th>Unit</th><th>Reference Range</th><th>Remarks</th></tr>
  </thead>
  <tbody>{results_rows}</tbody>
</table>
{"<h3>Pathologist Remarks</h3><p>" + report.pathologist_remarks + "</p>" if report.pathologist_remarks else ""}
<div class="signature"><p><strong>Reviewed and Authorised by:</strong> {pathologist_name}</p></div>
<div class="footer">
  <p>This report is electronically generated and is valid without a physical signature.</p>
  <p>Verification code: {report.verification_code}</p>
</div>
</body>
</html>"""


def _generate_reportlab_pdf(report, pdf_path):
    """Generate a real diagnostic report PDF using ReportLab and QRCode."""
    import qrcode
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        Image,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )
    styles = getSampleStyleSheet()
    elements = []

    # Header
    elements.append(Paragraph(f"<b>{report.laboratory.name}</b>", styles["Title"]))
    elements.append(
        Paragraph(
            f"{report.laboratory.address_line1}, {report.laboratory.city} | "
            f"Phone: {report.laboratory.phone} | Email: {report.laboratory.email}",
            styles["Normal"],
        )
    )
    elements.append(Spacer(1, 8 * mm))
    elements.append(Paragraph("<b>DIAGNOSTIC LABORATORY REPORT</b>", styles["Heading2"]))
    elements.append(Spacer(1, 4 * mm))

    report_dt = (report.released_at or report.approved_at or report.created_at).strftime("%d %b %Y %H:%M")
    meta_data = [
        ["Report Number:", report.report_number, "Patient ID:", report.patient.patient_id],
        ["Patient Name:", report.patient.full_name, "Order ID:", report.test_order.order_id],
        ["Report Date:", report_dt, "Verification Code:", str(report.verification_code)],
    ]
    meta_table = Table(meta_data, colWidths=[32 * mm, 55 * mm, 35 * mm, 52 * mm])
    meta_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
            ]
        )
    )
    elements.append(meta_table)
    elements.append(Spacer(1, 6 * mm))

    # Results table
    table_data = [["Test", "Result", "Unit", "Reference Range", "Flag"]]
    for rr in report.report_results.select_related("result__test").order_by("display_order"):
        result = rr.result
        flag = "CRITICAL" if result.is_critical else ("ABNORMAL" if result.is_abnormal else "Normal")
        table_data.append(
            [
                result.test.name,
                str(result.result_value),
                result.unit or "-",
                result.reference_range_display or "-",
                flag,
            ]
        )

    results_table = Table(table_data, colWidths=[55 * mm, 28 * mm, 24 * mm, 42 * mm, 25 * mm])
    results_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a3c5e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7f9fc")]),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(results_table)
    elements.append(Spacer(1, 6 * mm))

    if report.pathologist_remarks:
        elements.append(Paragraph("<b>Pathologist Remarks:</b>", styles["Heading4"]))
        elements.append(Paragraph(report.pathologist_remarks, styles["Normal"]))
        elements.append(Spacer(1, 4 * mm))

    pathologist_name = report.approved_by.full_name if report.approved_by else "Authorized Reviewer"
    elements.append(Paragraph(f"<b>Reviewed and Authorised by:</b> {pathologist_name}", styles["Normal"]))
    elements.append(Spacer(1, 6 * mm))

    # QR Code for report verification
    qr = qrcode.make(f"LABTRACK-VERIFY:{report.report_number}:{report.verification_code}")
    qr_buf = io.BytesIO()
    qr.save(qr_buf, format="PNG")
    qr_buf.seek(0)
    elements.append(Image(qr_buf, width=22 * mm, height=22 * mm))
    elements.append(
        Paragraph(
            f"<font size=8>Electronically generated report. Verify with code: {report.verification_code}</font>",
            styles["Normal"],
        )
    )

    doc.build(elements)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=120)
def generate_pdf_report_task(self, report_id):
    """
    Generate a PDF for a DiagnosticReport and save it to media storage.
    Uses WeasyPrint if available; falls back to ReportLab PDF generation.
    """
    try:
        from apps.reports.models import DiagnosticReport

        report = (
            DiagnosticReport.objects.prefetch_related(
                "report_results__result__test",
                "report_results__result__test_order__patient",
            )
            .select_related("laboratory", "patient", "test_order", "approved_by")
            .get(id=report_id)
        )

        reports_dir = os.path.join(settings.MEDIA_ROOT, "reports")
        os.makedirs(reports_dir, exist_ok=True)
        pdf_filename = f"{report.report_number}.pdf"
        pdf_path = os.path.join(reports_dir, pdf_filename)

        try:
            from weasyprint import HTML

            HTML(string=_build_report_html(report)).write_pdf(pdf_path)
            logger.info("PDF generated via WeasyPrint: %s", pdf_path)
        except Exception:
            _generate_reportlab_pdf(report, pdf_path)
            logger.info("PDF generated via ReportLab: %s", pdf_path)

        relative_path = f"reports/{pdf_filename}"
        DiagnosticReport.objects.filter(id=report_id).update(
            pdf_file=relative_path,
            pdf_generated_at=timezone.now(),
        )

        logger.info("PDF report task completed for report %s", report_id)
        return {"status": "success", "file": relative_path}

    except Exception as exc:
        logger.exception("generate_pdf_report_task failed for report_id=%s", report_id)
        raise self.retry(exc=exc)
