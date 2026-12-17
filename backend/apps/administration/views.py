"""
LabTrack Administration Views
Super-admin endpoints for system-wide configuration.
"""

import logging

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsSuperAdmin

logger = logging.getLogger("apps.administration")

# Key under which the "system" lab's settings are stored
_SYSTEM_LAB_CODE = "SYSTEM"


def _get_or_create_system_lab():
    """
    Return the special 'SYSTEM' Laboratory used for platform-wide settings.
    Creates it if it does not exist yet.
    """
    from apps.laboratory.models import Laboratory

    lab, _ = Laboratory.objects.get_or_create(
        code=_SYSTEM_LAB_CODE,
        defaults={
            "name": "LabTrack System",
            "email": "system@labtrack.internal",
            "phone": "0000000000",
            "address_line1": "System",
            "city": "System",
            "state": "System",
            "pincode": "000000",
        },
    )
    return lab


class SystemConfigView(APIView):
    """
    GET  /administration/config/        – return all system config key-value pairs
    POST /administration/config/        – create or update a config key
    DELETE /administration/config/{key}/ – remove a config key
    """

    permission_classes = [IsAuthenticated, IsSuperAdmin]

    def get(self, request):
        from apps.laboratory.models import LaboratorySettings

        lab = _get_or_create_system_lab()
        settings_qs = LaboratorySettings.objects.filter(laboratory=lab)
        data = {s.key: s.value for s in settings_qs}
        return Response({"success": True, "data": data}, status=status.HTTP_200_OK)

    def post(self, request):
        from apps.laboratory.models import LaboratorySettings

        key = request.data.get("key")
        value = request.data.get("value")
        description = request.data.get("description", "")

        if not key or value is None:
            return Response(
                {"success": False, "detail": "Both 'key' and 'value' are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        lab = _get_or_create_system_lab()
        setting, created = LaboratorySettings.objects.update_or_create(
            laboratory=lab,
            key=key,
            defaults={"value": str(value), "description": description},
        )

        return Response(
            {
                "success": True,
                "created": created,
                "data": {"key": setting.key, "value": setting.value, "description": setting.description},
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def delete(self, request, key=None):
        from apps.laboratory.models import LaboratorySettings

        if not key:
            return Response(
                {"success": False, "detail": "A config key must be provided in the URL."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        lab = _get_or_create_system_lab()
        deleted_count, _ = LaboratorySettings.objects.filter(laboratory=lab, key=key).delete()

        if deleted_count == 0:
            return Response(
                {"success": False, "detail": f"Config key '{key}' not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response({"success": True, "deleted_key": key}, status=status.HTTP_200_OK)
