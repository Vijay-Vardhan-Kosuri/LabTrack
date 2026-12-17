"""Unit tests for DiagnosticTest and TestCategory uniqueness."""
import pytest
from django.db import IntegrityError
from tests.factories import DiagnosticTestFactory, LaboratoryFactory, TestCategoryFactory


@pytest.mark.django_db
class TestDiagnosticTestUniqueness:
    def test_duplicate_test_code_in_same_lab_fails(self):
        lab = LaboratoryFactory()
        cat = TestCategoryFactory(laboratory=lab)
        DiagnosticTestFactory(laboratory=lab, category=cat, code="TSH-01")
        with pytest.raises(IntegrityError):
            DiagnosticTestFactory(laboratory=lab, category=cat, code="TSH-01")
