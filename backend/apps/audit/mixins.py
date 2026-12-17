"""
LabTrack Audit Mixins
Provides automatic audit logging for DRF ViewSets via AuditMixin.
"""
import logging
from django.utils import timezone

logger = logging.getLogger("apps.audit")


def log_audit(
    actor,
    action,
    resource_type,
    resource_id,
    resource_description="",
    changes=None,
    request=None,
    laboratory=None,
    status="success",
    failure_reason="",
):
    """
    Create an AuditLog record.

    Imported lazily to avoid circular imports at module load time.
    Safe to call from anywhere; failures are logged but never raised.
    """
    try:
        from apps.audit.models import AuditLog

        ip_address = None
        user_agent = ""

        if request is not None:
            ip_address = getattr(request, "client_ip", None)
            user_agent = getattr(request, "user_agent", "") or ""

        actor_email = ""
        if actor and hasattr(actor, "email"):
            actor_email = actor.email

        AuditLog(
            actor=actor,
            actor_email=actor_email,
            action=action,
            resource_type=resource_type,
            resource_id=str(resource_id) if resource_id else "",
            resource_description=resource_description,
            changes=changes or {},
            ip_address=ip_address,
            user_agent=user_agent,
            status=status,
            failure_reason=failure_reason,
            laboratory=laboratory,
            created_at=timezone.now(),
        ).save()
    except Exception:
        logger.exception(
            "Failed to create audit log. action=%s resource_type=%s resource_id=%s",
            action,
            resource_type,
            resource_id,
        )


class AuditMixin:
    """
    Mixin for DRF ModelViewSet subclasses.
    Overrides perform_create, perform_update, and perform_destroy to
    emit AuditLog entries automatically.

    The ViewSet must set `audit_resource_type` (str) or it defaults to
    the model's class name. Optionally set `audit_laboratory_field` to
    point at a FK field that holds the laboratory (default: "laboratory").
    """

    audit_resource_type: str = ""
    audit_laboratory_field: str = "laboratory"

    def _get_resource_type(self):
        if self.audit_resource_type:
            return self.audit_resource_type
        try:
            return self.queryset.model.__name__
        except AttributeError:
            return "Unknown"

    def _get_laboratory(self, instance):
        field = self.audit_laboratory_field
        return getattr(instance, field, None)

    def perform_create(self, serializer):
        instance = serializer.save()
        log_audit(
            actor=self.request.user,
            action=f"{self._get_resource_type().lower()}.create",
            resource_type=self._get_resource_type(),
            resource_id=str(instance.pk),
            resource_description=str(instance),
            request=self.request,
            laboratory=self._get_laboratory(instance),
        )
        return instance

    def perform_update(self, serializer):
        # Capture before state
        old_instance = serializer.instance
        old_data = {
            field: str(getattr(old_instance, field, ""))
            for field in serializer.validated_data
        }

        instance = serializer.save()

        new_data = {
            field: str(getattr(instance, field, ""))
            for field in serializer.validated_data
        }

        changes = {
            field: {"before": old_data.get(field), "after": new_data.get(field)}
            for field in new_data
            if old_data.get(field) != new_data.get(field)
        }

        log_audit(
            actor=self.request.user,
            action=f"{self._get_resource_type().lower()}.update",
            resource_type=self._get_resource_type(),
            resource_id=str(instance.pk),
            resource_description=str(instance),
            changes=changes,
            request=self.request,
            laboratory=self._get_laboratory(instance),
        )
        return instance

    def perform_destroy(self, instance):
        resource_id = str(instance.pk)
        description = str(instance)
        laboratory = self._get_laboratory(instance)
        super().perform_destroy(instance)
        log_audit(
            actor=self.request.user,
            action=f"{self._get_resource_type().lower()}.delete",
            resource_type=self._get_resource_type(),
            resource_id=resource_id,
            resource_description=description,
            request=self.request,
            laboratory=laboratory,
        )
