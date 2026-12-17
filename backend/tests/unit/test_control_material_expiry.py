"""Unit tests for ControlMaterial expiry check."""
import datetime
from decimal import Decimal
import pytest
from apps.quality_control.models import ControlMaterial


@pytest.mark.django_db
class TestControlMaterialExpiry:
    def test_is_expired_property(self, laboratory):
        expired = ControlMaterial.objects.create(
            laboratory=laboratory,
            name="Old Control",
            lot_number="LOT-OLD",
            expiry_date=datetime.date.today() - datetime.timedelta(days=1),
            level="normal",
            target_mean=Decimal("100.00"),
            target_sd=Decimal("2.00"),
        )
        valid = ControlMaterial.objects.create(
            laboratory=laboratory,
            name="Fresh Control",
            lot_number="LOT-NEW",
            expiry_date=datetime.date.today() + datetime.timedelta(days=30),
            level="normal",
            target_mean=Decimal("100.00"),
            target_sd=Decimal("2.00"),
        )
        assert expired.is_expired is True
        assert valid.is_expired is False
