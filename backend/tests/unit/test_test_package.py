"""Unit tests for TestPackage and TestPackageItem pricing."""
from decimal import Decimal
import pytest
from apps.test_catalog.models import TestPackage, TestPackageItem
from tests.factories import DiagnosticTestFactory


@pytest.mark.django_db
class TestPackagePricing:
    def test_package_contains_multiple_tests(self, laboratory):
        t1 = DiagnosticTestFactory(laboratory=laboratory, price=Decimal("300.00"))
        t2 = DiagnosticTestFactory(laboratory=laboratory, price=Decimal("400.00"))
        pkg = TestPackage.objects.create(
            laboratory=laboratory,
            name="Wellness Duo",
            code="PKG-UNIT-01",
            package_price=Decimal("550.00"),
            is_active=True,
        )
        TestPackageItem.objects.create(package=pkg, test=t1)
        TestPackageItem.objects.create(package=pkg, test=t2)
        assert pkg.package_items.count() == 2
        assert pkg.package_price < (t1.price + t2.price)
