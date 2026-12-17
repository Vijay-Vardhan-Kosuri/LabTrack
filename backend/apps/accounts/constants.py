"""
LabTrack Accounts - Role and Permission Constants
"""


class Role:
    SUPER_ADMIN = "super_admin"
    LAB_ADMIN = "lab_admin"
    RECEPTIONIST = "receptionist"
    PHLEBOTOMIST = "phlebotomist"
    LAB_TECHNICIAN = "lab_technician"
    PATHOLOGIST = "pathologist"
    ACCOUNTANT = "accountant"
    INVENTORY_MANAGER = "inventory_manager"
    PATIENT = "patient"

    CHOICES = [
        (SUPER_ADMIN, "Super Admin"),
        (LAB_ADMIN, "Laboratory Admin"),
        (RECEPTIONIST, "Receptionist"),
        (PHLEBOTOMIST, "Phlebotomist"),
        (LAB_TECHNICIAN, "Laboratory Technician"),
        (PATHOLOGIST, "Pathologist"),
        (ACCOUNTANT, "Accountant"),
        (INVENTORY_MANAGER, "Inventory Manager"),
        (PATIENT, "Patient"),
    ]

    STAFF_ROLES = [LAB_ADMIN, RECEPTIONIST, PHLEBOTOMIST, LAB_TECHNICIAN, PATHOLOGIST, ACCOUNTANT, INVENTORY_MANAGER]


class Permission:
    # Patient permissions
    PATIENT_VIEW = "patient.view"
    PATIENT_CREATE = "patient.create"
    PATIENT_UPDATE = "patient.update"
    PATIENT_DELETE = "patient.delete"
    PATIENT_VIEW_MEDICAL = "patient.view_medical"

    # Appointment permissions
    APPOINTMENT_VIEW = "appointment.view"
    APPOINTMENT_CREATE = "appointment.create"
    APPOINTMENT_UPDATE = "appointment.update"
    APPOINTMENT_CANCEL = "appointment.cancel"

    # Order permissions
    ORDER_VIEW = "order.view"
    ORDER_CREATE = "order.create"
    ORDER_UPDATE = "order.update"
    ORDER_CANCEL = "order.cancel"

    # Sample permissions
    SAMPLE_VIEW = "sample.view"
    SAMPLE_COLLECT = "sample.collect"
    SAMPLE_ACCEPT = "sample.accept"
    SAMPLE_REJECT = "sample.reject"
    SAMPLE_TRACK = "sample.track"

    # Test allocation permissions
    ALLOCATION_VIEW = "allocation.view"
    ALLOCATION_ASSIGN = "allocation.assign"
    ALLOCATION_REASSIGN = "allocation.reassign"

    # Result permissions
    RESULT_VIEW = "result.view"
    RESULT_ENTER = "result.enter"
    RESULT_REVIEW = "result.review"
    RESULT_APPROVE = "result.approve"

    # Report permissions
    REPORT_VIEW = "report.view"
    REPORT_GENERATE = "report.generate"
    REPORT_APPROVE = "report.approve"
    REPORT_RELEASE = "report.release"
    REPORT_DOWNLOAD = "report.download"

    # Billing permissions
    BILLING_VIEW = "billing.view"
    BILLING_CREATE = "billing.create"
    BILLING_UPDATE = "billing.update"
    BILLING_RECORD_PAYMENT = "billing.record_payment"
    BILLING_REFUND = "billing.refund"

    # Equipment permissions
    EQUIPMENT_VIEW = "equipment.view"
    EQUIPMENT_MANAGE = "equipment.manage"
    EQUIPMENT_MAINTENANCE = "equipment.maintenance"

    # Inventory permissions
    INVENTORY_VIEW = "inventory.view"
    INVENTORY_MANAGE = "inventory.manage"
    INVENTORY_PURCHASE = "inventory.purchase"

    # QC permissions
    QC_VIEW = "qc.view"
    QC_MANAGE = "qc.manage"

    # Admin permissions
    USER_MANAGE = "user.manage"
    ROLE_MANAGE = "role.manage"
    LAB_MANAGE = "lab.manage"
    SETTINGS_MANAGE = "settings.manage"
    AUDIT_VIEW = "audit.view"
    ANALYTICS_VIEW = "analytics.view"

    # Test catalog permissions
    CATALOG_VIEW = "catalog.view"
    CATALOG_MANAGE = "catalog.manage"


# Default permissions for each role
ROLE_DEFAULT_PERMISSIONS = {
    Role.SUPER_ADMIN: list(vars(Permission).values()),  # All permissions
    Role.LAB_ADMIN: [
        Permission.PATIENT_VIEW,
        Permission.PATIENT_CREATE,
        Permission.PATIENT_UPDATE,
        Permission.PATIENT_VIEW_MEDICAL,
        Permission.APPOINTMENT_VIEW,
        Permission.APPOINTMENT_CREATE,
        Permission.APPOINTMENT_UPDATE,
        Permission.APPOINTMENT_CANCEL,
        Permission.ORDER_VIEW,
        Permission.ORDER_CREATE,
        Permission.ORDER_UPDATE,
        Permission.ORDER_CANCEL,
        Permission.SAMPLE_VIEW,
        Permission.SAMPLE_COLLECT,
        Permission.SAMPLE_ACCEPT,
        Permission.SAMPLE_REJECT,
        Permission.SAMPLE_TRACK,
        Permission.ALLOCATION_VIEW,
        Permission.ALLOCATION_ASSIGN,
        Permission.ALLOCATION_REASSIGN,
        Permission.RESULT_VIEW,
        Permission.RESULT_ENTER,
        Permission.RESULT_REVIEW,
        Permission.RESULT_APPROVE,
        Permission.REPORT_VIEW,
        Permission.REPORT_GENERATE,
        Permission.REPORT_APPROVE,
        Permission.REPORT_RELEASE,
        Permission.REPORT_DOWNLOAD,
        Permission.BILLING_VIEW,
        Permission.BILLING_CREATE,
        Permission.BILLING_UPDATE,
        Permission.BILLING_RECORD_PAYMENT,
        Permission.BILLING_REFUND,
        Permission.EQUIPMENT_VIEW,
        Permission.EQUIPMENT_MANAGE,
        Permission.EQUIPMENT_MAINTENANCE,
        Permission.INVENTORY_VIEW,
        Permission.INVENTORY_MANAGE,
        Permission.INVENTORY_PURCHASE,
        Permission.QC_VIEW,
        Permission.QC_MANAGE,
        Permission.USER_MANAGE,
        Permission.SETTINGS_MANAGE,
        Permission.ANALYTICS_VIEW,
        Permission.CATALOG_VIEW,
        Permission.CATALOG_MANAGE,
        Permission.AUDIT_VIEW,
    ],
    Role.RECEPTIONIST: [
        Permission.PATIENT_VIEW,
        Permission.PATIENT_CREATE,
        Permission.PATIENT_UPDATE,
        Permission.APPOINTMENT_VIEW,
        Permission.APPOINTMENT_CREATE,
        Permission.APPOINTMENT_UPDATE,
        Permission.APPOINTMENT_CANCEL,
        Permission.ORDER_VIEW,
        Permission.ORDER_CREATE,
        Permission.ORDER_CANCEL,
        Permission.SAMPLE_VIEW,
        Permission.SAMPLE_TRACK,
        Permission.BILLING_VIEW,
        Permission.BILLING_CREATE,
        Permission.BILLING_RECORD_PAYMENT,
        Permission.REPORT_VIEW,
        Permission.REPORT_DOWNLOAD,
        Permission.CATALOG_VIEW,
    ],
    Role.PHLEBOTOMIST: [
        Permission.PATIENT_VIEW,
        Permission.SAMPLE_VIEW,
        Permission.SAMPLE_COLLECT,
        Permission.SAMPLE_TRACK,
        Permission.ORDER_VIEW,
    ],
    Role.LAB_TECHNICIAN: [
        Permission.PATIENT_VIEW,
        Permission.SAMPLE_VIEW,
        Permission.SAMPLE_TRACK,
        Permission.ALLOCATION_VIEW,
        Permission.RESULT_VIEW,
        Permission.RESULT_ENTER,
        Permission.EQUIPMENT_VIEW,
        Permission.INVENTORY_VIEW,
        Permission.QC_VIEW,
        Permission.CATALOG_VIEW,
    ],
    Role.PATHOLOGIST: [
        Permission.PATIENT_VIEW,
        Permission.PATIENT_VIEW_MEDICAL,
        Permission.SAMPLE_VIEW,
        Permission.SAMPLE_TRACK,
        Permission.RESULT_VIEW,
        Permission.RESULT_REVIEW,
        Permission.RESULT_APPROVE,
        Permission.REPORT_VIEW,
        Permission.REPORT_GENERATE,
        Permission.REPORT_APPROVE,
        Permission.REPORT_RELEASE,
        Permission.QC_VIEW,
        Permission.CATALOG_VIEW,
    ],
    Role.ACCOUNTANT: [
        Permission.PATIENT_VIEW,
        Permission.ORDER_VIEW,
        Permission.BILLING_VIEW,
        Permission.BILLING_CREATE,
        Permission.BILLING_UPDATE,
        Permission.BILLING_RECORD_PAYMENT,
        Permission.BILLING_REFUND,
        Permission.ANALYTICS_VIEW,
    ],
    Role.INVENTORY_MANAGER: [
        Permission.INVENTORY_VIEW,
        Permission.INVENTORY_MANAGE,
        Permission.INVENTORY_PURCHASE,
        Permission.EQUIPMENT_VIEW,
    ],
    Role.PATIENT: [
        Permission.APPOINTMENT_VIEW,
        Permission.ORDER_VIEW,
        Permission.SAMPLE_TRACK,
        Permission.REPORT_VIEW,
        Permission.REPORT_DOWNLOAD,
        Permission.BILLING_VIEW,
    ],
}
