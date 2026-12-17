"""
Management command to seed realistic initial laboratory data for development/demo.
"""

from datetime import date
from decimal import Decimal

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.constants import Role
from apps.accounts.models import RoleModel, User, UserRole
from apps.laboratory.models import Department, Laboratory, LaboratoryMembership
from apps.patients.models import Doctor, Patient
from apps.test_catalog.models import (
    DiagnosticTest,
    ReferenceRange,
    TestCategory,
    TestPackage,
    TestPackageItem,
)


class Command(BaseCommand):
    help = "Seed demo laboratory, users, test catalog, and sample patients."

    @transaction.atomic
    def handle(self, *args, **options):
        call_command("seed_rbac")

        lab, _ = Laboratory.objects.get_or_create(
            code="LAB-MAIN",
            defaults={
                "name": "LabTrack Central Diagnostics",
                "email": "central@labtrack.local",
                "phone": "+91-9876543210",
                "address_line1": "100 Medical Plaza, MG Road",
                "city": "Bengaluru",
                "state": "Karnataka",
                "pincode": "560001",
                "is_active": True,
            },
        )

        for code, name in [
            ("HEM", "Hematology"),
            ("BIO", "Biochemistry"),
            ("MIC", "Microbiology"),
            ("IMM", "Immunology"),
        ]:
            Department.objects.get_or_create(
                laboratory=lab,
                code=code,
                defaults={"name": name, "is_active": True},
            )

        demo_users = [
            ("superadmin@labtrack.local", "Super", "Admin", Role.SUPER_ADMIN),
            ("labadmin@labtrack.local", "Asha", "Menon", Role.LAB_ADMIN),
            ("reception@labtrack.local", "Riya", "Sharma", Role.RECEPTIONIST),
            ("phlebotomist@labtrack.local", "Vikram", "Patel", Role.PHLEBOTOMIST),
            ("technician@labtrack.local", "Arjun", "Nair", Role.LAB_TECHNICIAN),
            ("pathologist@labtrack.local", "Dr. Kavita", "Rao", Role.PATHOLOGIST),
            ("accountant@labtrack.local", "Suresh", "Iyer", Role.ACCOUNTANT),
            ("inventory@labtrack.local", "Meera", "Joshi", Role.INVENTORY_MANAGER),
        ]

        for email, first, last, role_name in demo_users:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "is_active": True,
                    "is_email_verified": True,
                    "is_staff": role_name == Role.SUPER_ADMIN,
                    "is_superuser": role_name == Role.SUPER_ADMIN,
                },
            )
            if created:
                user.set_password("LabTrack@2026!")
                user.save()

            role = RoleModel.objects.get(name=role_name)
            UserRole.objects.get_or_create(
                user=user,
                role=role,
                laboratory=None if role_name == Role.SUPER_ADMIN else lab,
                defaults={"is_active": True},
            )
            if role_name != Role.SUPER_ADMIN:
                LaboratoryMembership.objects.get_or_create(
                    user=user,
                    laboratory=lab,
                    defaults={"is_active": True},
                )

        Doctor.objects.get_or_create(
            laboratory=lab,
            registration_number="MCI-102938",
            defaults={
                "name": "Rajesh Kulkarni",
                "specialization": "Internal Medicine",
                "phone": "+91-9811122233",
                "email": "dr.kulkarni@clinic.local",
            },
        )

        cat_hem, _ = TestCategory.objects.get_or_create(
            laboratory=lab, code="HEM", defaults={"name": "Hematology", "description": "Blood cell tests"}
        )
        cat_bio, _ = TestCategory.objects.get_or_create(
            laboratory=lab, code="BIO", defaults={"name": "Biochemistry", "description": "Metabolic & organ panels"}
        )

        tests_spec = [
            (
                "CBC",
                "Complete Blood Count",
                cat_hem,
                "blood",
                "numeric",
                "10^3/uL",
                Decimal("450.00"),
                Decimal("4.0"),
                Decimal("11.0"),
            ),
            (
                "HB",
                "Hemoglobin",
                cat_hem,
                "blood",
                "numeric",
                "g/dL",
                Decimal("200.00"),
                Decimal("12.0"),
                Decimal("17.5"),
            ),
            (
                "FBS",
                "Fasting Blood Sugar",
                cat_bio,
                "serum",
                "numeric",
                "mg/dL",
                Decimal("180.00"),
                Decimal("70.0"),
                Decimal("99.0"),
            ),
            ("HBA1C", "HbA1c", cat_bio, "blood", "numeric", "%", Decimal("550.00"), Decimal("4.0"), Decimal("5.6")),
            (
                "LIPID",
                "Lipid Profile",
                cat_bio,
                "serum",
                "numeric",
                "mg/dL",
                Decimal("750.00"),
                Decimal("0.0"),
                Decimal("200.0"),
            ),
        ]
        created_tests = []
        for code, name, cat, sample_type, result_type, unit, price, min_val, max_val in tests_spec:
            test, _ = DiagnosticTest.objects.get_or_create(
                laboratory=lab,
                code=code,
                defaults={
                    "name": name,
                    "category": cat,
                    "sample_type": sample_type,
                    "result_type": result_type,
                    "price": price,
                    "processing_time_hours": 6,
                    "is_active": True,
                },
            )
            ReferenceRange.objects.get_or_create(
                test=test,
                gender="all",
                age_min_years=0,
                age_max_years=120,
                defaults={"normal_min": min_val, "normal_max": max_val, "unit": unit},
            )
            created_tests.append(test)

        pkg, _ = TestPackage.objects.get_or_create(
            laboratory=lab,
            code="PKG-BASIC",
            defaults={
                "name": "Basic Health Checkup",
                "description": "CBC, Fasting Blood Sugar, and Lipid Profile",
                "package_price": Decimal("1150.00"),
                "is_active": True,
            },
        )
        for t in [created_tests[0], created_tests[2], created_tests[4]]:
            TestPackageItem.objects.get_or_create(package=pkg, test=t)

        Patient.objects.get_or_create(
            patient_id="PAT-DEMO-0001",
            defaults={
                "laboratory": lab,
                "first_name": "Ananya",
                "last_name": "Verma",
                "date_of_birth": date(1992, 5, 14),
                "gender": "female",
                "blood_group": "O+",
                "phone": "+91-9900112233",
                "email": "ananya.verma@example.com",
                "city": "Bengaluru",
                "state": "Karnataka",
            },
        )

        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))
