# Database Schema & Entity Relationships

LabTrack uses **MySQL 8.0+** (`utf8mb4` / `STRICT_TRANS_TABLES`) with UUID primary keys (`UUIDTimestampedModel`) on all domain tables, foreign-key constraints, composite indexes, and atomic transactions.

```mermaid
erDiagram
    Laboratory ||--o{ Department : has
    Laboratory ||--o{ Patient : registers
    Laboratory ||--o{ DiagnosticTest : offers
    Laboratory ||--o{ Equipment : operates
    Laboratory ||--o{ InventoryItem : stocks
    User ||--o{ UserRole : holds
    RoleModel ||--o{ UserRole : assigned_to
    RoleModel ||--o{ RolePermission : grants
    PermissionModel ||--o{ RolePermission : mapped_in
    Patient ||--o| PatientMedicalInformation : has
    Patient ||--o{ Appointment : books
    Patient ||--o{ TestOrder : places
    TestOrder ||--|{ TestOrderItem : contains
    TestOrder ||--|| Invoice : billed_by
    Invoice ||--o{ Payment : receives
    Payment ||--o{ Refund : may_have
    TestOrder ||--o{ Sample : generates
    Sample ||--o{ SampleTrackingEvent : logs
    Sample ||--o| SampleLabel : labeled_by
    Sample ||--o{ SampleRejection : may_have
    TestOrderItem ||--o{ TestAllocation : allocated_via
    TestOrderItem ||--o{ TestResult : produces
    TestResult ||--o{ ResultVersion : versions
    TestResult ||--o{ ResultReview : reviewed_in
    TestOrder ||--o| DiagnosticReport : summarized_in
    DiagnosticReport ||--o{ ReportApproval : approved_by
```
