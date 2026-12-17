# Role-Based Access Control (RBAC)

LabTrack implements a 9-role RBAC system with granular `module.action` permissions enforced on every backend endpoint.

| Role | Code | Primary Responsibilities |
|---|---|---|
| Super Admin | `super_admin` | Multi-lab management, user/role/permission administration, global analytics, system settings |
| Laboratory Admin | `lab_admin` | Laboratory staff, test catalog, equipment, inventory, operational analytics |
| Receptionist | `receptionist` | Patient registration, appointments, test orders, invoice creation, payment collection |
| Phlebotomist | `phlebotomist` | Sample collection, barcode/label generation, sample rejection/recollection |
| Laboratory Technician | `lab_technician` | Sample reception/acceptance, test processing, result entry, QC runs |
| Pathologist | `pathologist` | Result review, approval/rejection, clinical remarks, report release |
| Accountant | `accountant` | Invoices, payments, discounts, refunds, financial reporting |
| Inventory Manager | `inventory_manager` | Reagents, consumables, suppliers, purchase orders, batch/expiry tracking |
| Patient | `patient` | Personal profile, appointments, sample status, released PDF reports, invoices |

## Security Guarantees
- **No Frontend-Only Checks**: Every DRF `ViewSet` and `APIView` enforces `permission_classes` and queryset scoping.
- **No Self-Approval**: Technicians cannot approve their own submitted results (`IsPathologist` required).
- **Patient Isolation**: Patients can only view their own `Patient`, `TestOrder`, `Invoice`, and `released` `DiagnosticReport` records.
