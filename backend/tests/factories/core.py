"""Factory Boy factories for LabTrack core models."""
import datetime
from decimal import Decimal
import factory
from factory.django import DjangoModelFactory

from apps.accounts.models import User
from apps.laboratory.models import Department, Laboratory
from apps.patients.models import Doctor, Patient
from apps.test_catalog.models import DiagnosticTest, ReferenceRange, TestCategory, TestOrder


class LaboratoryFactory(DjangoModelFactory):
    class Meta:
        model = Laboratory

    name = factory.Sequence(lambda n: f"Diagnostic Lab {n}")
    code = factory.Sequence(lambda n: f"LAB-{n:04d}")
    email = factory.Sequence(lambda n: f"lab{n}@labtrack.test")
    phone = "+91-9876543210"
    address_line1 = "100 Health Avenue"
    city = "Bengaluru"
    state = "Karnataka"
    pincode = "560001"
    is_active = True


class DepartmentFactory(DjangoModelFactory):
    class Meta:
        model = Department

    laboratory = factory.SubFactory(LaboratoryFactory)
    name = factory.Sequence(lambda n: f"Department {n}")
    code = factory.Sequence(lambda n: f"DEPT-{n:03d}")
    is_active = True


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@labtrack.test")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    phone = "+91-9800000000"
    is_active = True
    is_email_verified = True

    @factory.post_generation
    def password(self, create, extracted, **kwargs):
        pwd = extracted or "TestPassword@123!"
        self.set_password(pwd)
        if create:
            self.save()


class PatientFactory(DjangoModelFactory):
    class Meta:
        model = Patient

    patient_id = factory.Sequence(lambda n: f"PAT-2026-{n:05d}")
    laboratory = factory.SubFactory(LaboratoryFactory)
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    date_of_birth = datetime.date(1990, 6, 15)
    gender = "female"
    blood_group = "O+"
    phone = factory.Sequence(lambda n: f"+91-99000{n:05d}")
    email = factory.Sequence(lambda n: f"patient{n}@example.com")
    is_active = True


class DoctorFactory(DjangoModelFactory):
    class Meta:
        model = Doctor

    laboratory = factory.SubFactory(LaboratoryFactory)
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    registration_number = factory.Sequence(lambda n: f"REG-{n:06d}")
    specialization = "General Medicine"
    phone = "+91-9811111111"


class TestCategoryFactory(DjangoModelFactory):
    class Meta:
        model = TestCategory

    laboratory = factory.SubFactory(LaboratoryFactory)
    name = factory.Sequence(lambda n: f"Category {n}")
    code = factory.Sequence(lambda n: f"CAT-{n:03d}")
    description = "Diagnostic test category"


class DiagnosticTestFactory(DjangoModelFactory):
    class Meta:
        model = DiagnosticTest

    laboratory = factory.SubFactory(LaboratoryFactory)
    category = factory.SubFactory(TestCategoryFactory, laboratory=factory.SelfAttribute("..laboratory"))
    code = factory.Sequence(lambda n: f"TST-{n:04d}")
    name = factory.Sequence(lambda n: f"Diagnostic Test {n}")
    sample_type = "blood"
    result_type = "numeric"
    price = Decimal("500.00")
    processing_time_hours = 6
    is_active = True


class ReferenceRangeFactory(DjangoModelFactory):
    class Meta:
        model = ReferenceRange

    test = factory.SubFactory(DiagnosticTestFactory)
    gender = "all"
    age_min_years = 0
    age_max_years = 120
    normal_min = Decimal("70.00")
    normal_max = Decimal("110.00")
    unit = "mg/dL"


class TestOrderFactory(DjangoModelFactory):
    class Meta:
        model = TestOrder

    order_id = factory.Sequence(lambda n: f"ORD-2026-{n:05d}")
    laboratory = factory.SubFactory(LaboratoryFactory)
    patient = factory.SubFactory(PatientFactory)
    priority = "routine"
    status = "pending"
    subtotal = Decimal("500.00")
    total_amount = Decimal("500.00")
