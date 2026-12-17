"""
LabTrack Test Catalog Models
Diagnostic test definitions, categories, packages, reference ranges, and test orders.
"""
from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator
from apps.core.models import UUIDTimestampedModel


class TestCategory(UUIDTimestampedModel):
    """Category grouping for diagnostic tests."""
    CATEGORY_CHOICES = [
        ("hematology", "Hematology"),
        ("biochemistry", "Biochemistry"),
        ("clinical_pathology", "Clinical Pathology"),
        ("microbiology", "Microbiology"),
        ("immunology", "Immunology"),
        ("serology", "Serology"),
        ("endocrinology", "Endocrinology"),
        ("molecular", "Molecular Diagnostics"),
        ("histopathology", "Histopathology"),
        ("cytology", "Cytology"),
        ("other", "Other"),
    ]
    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.CASCADE, related_name="test_categories"
    )
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20)
    category_type = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="other")
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "test_categories"
        unique_together = [("laboratory", "code")]
        ordering = ["display_order", "name"]

    def __str__(self):
        return f"{self.name} ({self.laboratory.code})"


class DiagnosticTest(UUIDTimestampedModel):
    """An individual diagnostic test definition."""
    SAMPLE_TYPE_CHOICES = [
        ("blood", "Blood"), ("serum", "Serum"), ("plasma", "Plasma"),
        ("urine", "Urine"), ("stool", "Stool"), ("swab", "Swab"),
        ("csf", "CSF"), ("sputum", "Sputum"), ("tissue", "Tissue"),
        ("other", "Other"),
    ]
    RESULT_TYPE_CHOICES = [
        ("numeric", "Numeric"), ("text", "Text"), ("qualitative", "Qualitative"),
        ("panel", "Panel"),
    ]

    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.CASCADE, related_name="diagnostic_tests"
    )
    category = models.ForeignKey(TestCategory, on_delete=models.PROTECT, related_name="tests")
    department = models.ForeignKey(
        "laboratory.Department", null=True, blank=True, on_delete=models.SET_NULL, related_name="tests"
    )

    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20)
    description = models.TextField(blank=True)

    # Specimen
    sample_type = models.CharField(max_length=20, choices=SAMPLE_TYPE_CHOICES)
    specimen_volume = models.CharField(max_length=50, blank=True)
    container_type = models.CharField(max_length=100, blank=True)
    preparation_instructions = models.TextField(blank=True)

    # Processing
    processing_time_hours = models.PositiveIntegerField(default=24)
    methodology = models.CharField(max_length=200, blank=True)
    result_type = models.CharField(max_length=15, choices=RESULT_TYPE_CHOICES, default="numeric")

    # Pricing
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))])

    # Status
    is_active = models.BooleanField(default=True)
    is_critical_test = models.BooleanField(default=False)

    class Meta:
        db_table = "diagnostic_tests"
        unique_together = [("laboratory", "code")]
        indexes = [
            models.Index(fields=["laboratory", "is_active"]),
            models.Index(fields=["code"]),
        ]

    def __str__(self):
        return f"{self.code} - {self.name}"


class ReferenceRange(UUIDTimestampedModel):
    """
    Reference range for a diagnostic test.
    Ranges can vary by age group, gender, and unit.
    These are laboratory-configured values and do not represent universal medical standards.
    """
    GENDER_CHOICES = [("male", "Male"), ("female", "Female"), ("all", "All")]

    test = models.ForeignKey(DiagnosticTest, on_delete=models.CASCADE, related_name="reference_ranges")
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default="all")
    age_min_years = models.PositiveIntegerField(null=True, blank=True)
    age_max_years = models.PositiveIntegerField(null=True, blank=True)
    normal_min = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    normal_max = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    critical_low = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    critical_high = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    unit = models.CharField(max_length=50, blank=True)
    normal_text = models.CharField(max_length=200, blank=True)  # For qualitative results
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "test_reference_ranges"

    def get_normal_range_display(self):
        if self.normal_min is not None and self.normal_max is not None:
            return f"{self.normal_min} - {self.normal_max} {self.unit}".strip()
        return self.normal_text or "N/A"


class TestPackage(UUIDTimestampedModel):
    """A bundle of tests sold together at a package price."""
    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.CASCADE, related_name="test_packages"
    )
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    tests = models.ManyToManyField(DiagnosticTest, through="TestPackageItem", related_name="packages")
    individual_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    package_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))])
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "test_packages"
        unique_together = [("laboratory", "code")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    @property
    def discount_amount(self):
        return self.individual_price - self.package_price


class TestPackageItem(UUIDTimestampedModel):
    package = models.ForeignKey(TestPackage, on_delete=models.CASCADE, related_name="package_items")
    test = models.ForeignKey(DiagnosticTest, on_delete=models.CASCADE, related_name="package_items")

    class Meta:
        db_table = "test_package_items"
        unique_together = [("package", "test")]


# ─── TEST ORDER ───────────────────────────────────────────────────────────────

class TestOrder(UUIDTimestampedModel):
    """A diagnostic test order placed for a patient."""
    STATUS_PENDING = "pending"
    STATUS_CONFIRMED = "confirmed"
    STATUS_SAMPLE_COLLECTION = "sample_collection"
    STATUS_PROCESSING = "processing"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_SAMPLE_COLLECTION, "Sample Collection"),
        (STATUS_PROCESSING, "Processing"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    PRIORITY_ROUTINE = "routine"
    PRIORITY_URGENT = "urgent"
    PRIORITY_STAT = "stat"
    PRIORITY_CHOICES = [
        (PRIORITY_ROUTINE, "Routine"),
        (PRIORITY_URGENT, "Urgent"),
        (PRIORITY_STAT, "STAT"),
    ]

    order_id = models.CharField(max_length=30, unique=True, db_index=True)
    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.PROTECT, related_name="test_orders"
    )
    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.PROTECT, related_name="test_orders"
    )
    referring_doctor = models.ForeignKey(
        "patients.Doctor", null=True, blank=True, on_delete=models.SET_NULL, related_name="test_orders"
    )
    created_by = models.ForeignKey(
        "accounts.User", null=True, on_delete=models.SET_NULL, related_name="created_orders"
    )

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default=PRIORITY_ROUTINE)

    # Pricing
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))

    clinical_notes = models.TextField(blank=True)
    cancel_reason = models.TextField(blank=True)
    cancelled_by = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="cancelled_orders"
    )
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "test_orders"
        indexes = [
            models.Index(fields=["laboratory", "status"]),
            models.Index(fields=["patient", "-created_at"]),
            models.Index(fields=["order_id"]),
        ]

    def __str__(self):
        return f"{self.order_id} - {self.patient.full_name}"

    def recalculate_totals(self):
        """Recompute subtotal and total from order items."""
        from decimal import Decimal as D
        subtotal = sum(item.unit_price * item.quantity for item in self.items.all())
        self.subtotal = subtotal
        self.total_amount = subtotal - self.discount_amount
        self.save(update_fields=["subtotal", "total_amount"])


class TestOrderItem(UUIDTimestampedModel):
    """A single test or package within a test order."""
    ITEM_TYPE_TEST = "test"
    ITEM_TYPE_PACKAGE = "package"
    ITEM_TYPE_CHOICES = [
        (ITEM_TYPE_TEST, "Individual Test"),
        (ITEM_TYPE_PACKAGE, "Package"),
    ]

    order = models.ForeignKey(TestOrder, on_delete=models.CASCADE, related_name="items")
    item_type = models.CharField(max_length=10, choices=ITEM_TYPE_CHOICES)
    test = models.ForeignKey(
        DiagnosticTest, null=True, blank=True, on_delete=models.PROTECT, related_name="order_items"
    )
    package = models.ForeignKey(
        TestPackage, null=True, blank=True, on_delete=models.PROTECT, related_name="order_items"
    )
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "test_order_items"

    @property
    def line_total(self):
        return (self.unit_price * self.quantity) - self.discount

    @property
    def item_name(self):
        if self.item_type == self.ITEM_TYPE_TEST and self.test:
            return self.test.name
        if self.item_type == self.ITEM_TYPE_PACKAGE and self.package:
            return self.package.name
        return "Unknown"
