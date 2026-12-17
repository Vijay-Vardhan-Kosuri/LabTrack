# Laboratory Workflow

1. **Registration & Ordering**: Receptionist registers patient, books appointment (optional), creates `TestOrder`, and generates `Invoice`.
2. **Billing**: Receptionist or Accountant records full or partial payment (`Payment`), with configurable taxes and authorized discounts.
3. **Collection & Reception**: Phlebotomist collects specimen, generates barcode label, and delivers to lab; lab staff receive and accept/reject.
4. **Allocation & Processing**: Eligible technicians are assigned tests (`TestAllocation`), verify equipment availability and QC status, and enter results (`TestResult`).
5. **Pathologist Verification**: System auto-evaluates reference ranges (normal/abnormal/critical). Pathologist reviews, requests corrections if needed, and approves.
6. **Report Release & Notification**: Celery generates signed PDF with QR verification code (`DiagnosticReport`); Pathologist releases it, notifying the patient.
