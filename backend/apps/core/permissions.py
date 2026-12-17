"""
LabTrack Core Permission Classes
Backend-enforced access control for all API endpoints.
"""
from rest_framework.permissions import BasePermission
from apps.accounts.constants import Role


class IsSuperAdmin(BasePermission):
    """Grants access to Super Admins only."""
    message = "Super Admin access is required."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.has_role(Role.SUPER_ADMIN))


class IsLabAdmin(BasePermission):
    """Grants access to Laboratory Admins and Super Admins."""
    message = "Laboratory Admin access is required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_any_role([Role.SUPER_ADMIN, Role.LAB_ADMIN])
        )


class IsReceptionist(BasePermission):
    message = "Receptionist access is required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_any_role([Role.SUPER_ADMIN, Role.LAB_ADMIN, Role.RECEPTIONIST])
        )


class IsPhlebotomist(BasePermission):
    message = "Phlebotomist access is required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_any_role(
                [Role.SUPER_ADMIN, Role.LAB_ADMIN, Role.PHLEBOTOMIST]
            )
        )


class IsLabTechnician(BasePermission):
    message = "Laboratory Technician access is required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_any_role(
                [Role.SUPER_ADMIN, Role.LAB_ADMIN, Role.LAB_TECHNICIAN]
            )
        )


class IsPathologist(BasePermission):
    message = "Pathologist access is required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_any_role(
                [Role.SUPER_ADMIN, Role.LAB_ADMIN, Role.PATHOLOGIST]
            )
        )


class IsAccountant(BasePermission):
    message = "Accountant access is required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_any_role(
                [Role.SUPER_ADMIN, Role.LAB_ADMIN, Role.ACCOUNTANT]
            )
        )


class IsInventoryManager(BasePermission):
    message = "Inventory Manager access is required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.has_any_role(
                [Role.SUPER_ADMIN, Role.LAB_ADMIN, Role.INVENTORY_MANAGER]
            )
        )


class IsPatient(BasePermission):
    message = "Patient access is required."

    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and request.user.has_role(Role.PATIENT)
        )


class IsLabStaff(BasePermission):
    """Any laboratory staff member (not patient)."""
    message = "Laboratory staff access is required."

    def has_permission(self, request, view):
        staff_roles = [
            Role.SUPER_ADMIN,
            Role.LAB_ADMIN,
            Role.RECEPTIONIST,
            Role.PHLEBOTOMIST,
            Role.LAB_TECHNICIAN,
            Role.PATHOLOGIST,
            Role.ACCOUNTANT,
            Role.INVENTORY_MANAGER,
        ]
        return bool(
            request.user and request.user.is_authenticated and request.user.has_any_role(staff_roles)
        )


class IsLabMember(BasePermission):
    """
    Checks that the user belongs to the laboratory referenced by the view.
    Views using this permission must implement get_laboratory_id().
    """
    message = "You do not have access to this laboratory."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.has_role(Role.SUPER_ADMIN):
            return True
        lab_id = getattr(view, "get_laboratory_id", lambda: None)()
        if lab_id is None:
            return True
        return request.user.laboratory_memberships.filter(laboratory_id=lab_id, is_active=True).exists()


class HasPermission(BasePermission):
    """
    Dynamic permission check. Set required_permission on the view.
    """
    def has_permission(self, request, view):
        required = getattr(view, "required_permission", None)
        if required is None:
            return True
        return bool(request.user and request.user.is_authenticated and request.user.has_permission(required))


class OwnsPatientRecord(BasePermission):
    """Patients can only access their own records."""
    message = "You can only access your own records."

    def has_object_permission(self, request, view, obj):
        from apps.accounts.constants import Role
        if request.user.has_any_role([Role.SUPER_ADMIN, Role.LAB_ADMIN, Role.RECEPTIONIST,
                                       Role.PATHOLOGIST, Role.LAB_TECHNICIAN]):
            return True
        if request.user.has_role(Role.PATIENT):
            patient = getattr(obj, "patient", obj)
            return hasattr(patient, "user") and patient.user == request.user
        return False
