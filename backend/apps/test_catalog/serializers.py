"""
LabTrack Test Catalog Serializers
"""

from decimal import Decimal

from rest_framework import serializers

from apps.core.utils import generate_order_id

from .models import (
    DiagnosticTest,
    ReferenceRange,
    TestCategory,
    TestOrder,
    TestOrderItem,
    TestPackage,
    TestPackageItem,
)


class TestCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCategory
        fields = [
            "id",
            "laboratory",
            "name",
            "code",
            "category_type",
            "description",
            "display_order",
            "is_active",
        ]
        read_only_fields = ["id"]


class ReferenceRangeSerializer(serializers.ModelSerializer):
    normal_range_display = serializers.CharField(source="get_normal_range_display", read_only=True)

    class Meta:
        model = ReferenceRange
        fields = [
            "id",
            "gender",
            "age_min_years",
            "age_max_years",
            "normal_min",
            "normal_max",
            "critical_low",
            "critical_high",
            "unit",
            "normal_text",
            "notes",
            "normal_range_display",
            "is_active",
        ]
        read_only_fields = ["id"]


class DiagnosticTestSerializer(serializers.ModelSerializer):
    reference_ranges = ReferenceRangeSerializer(many=True, read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = DiagnosticTest
        fields = [
            "id",
            "laboratory",
            "category",
            "category_name",
            "department",
            "name",
            "code",
            "description",
            "sample_type",
            "specimen_volume",
            "container_type",
            "preparation_instructions",
            "processing_time_hours",
            "methodology",
            "result_type",
            "price",
            "is_active",
            "is_critical_test",
            "reference_ranges",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class DiagnosticTestListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = DiagnosticTest
        fields = ["id", "code", "name", "category_name", "sample_type", "price", "processing_time_hours", "is_active"]


class TestPackageItemSerializer(serializers.ModelSerializer):
    test_name = serializers.CharField(source="test.name", read_only=True)
    test_code = serializers.CharField(source="test.code", read_only=True)

    class Meta:
        model = TestPackageItem
        fields = ["id", "test", "test_name", "test_code"]


class TestPackageSerializer(serializers.ModelSerializer):
    package_items = TestPackageItemSerializer(many=True, read_only=True)
    discount_amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = TestPackage
        fields = [
            "id",
            "laboratory",
            "name",
            "code",
            "description",
            "individual_price",
            "package_price",
            "discount_amount",
            "is_active",
            "package_items",
        ]
        read_only_fields = ["id"]


# ─── TEST ORDER ───────────────────────────────────────────────────────────────


class TestOrderItemCreateSerializer(serializers.Serializer):
    item_type = serializers.ChoiceField(choices=["test", "package"])
    test_id = serializers.UUIDField(required=False, allow_null=True)
    package_id = serializers.UUIDField(required=False, allow_null=True)
    quantity = serializers.IntegerField(default=1, min_value=1)

    def validate(self, data):
        if data["item_type"] == "test" and not data.get("test_id"):
            raise serializers.ValidationError("test_id is required for item_type 'test'.")
        if data["item_type"] == "package" and not data.get("package_id"):
            raise serializers.ValidationError("package_id is required for item_type 'package'.")
        return data


class TestOrderCreateSerializer(serializers.ModelSerializer):
    items = TestOrderItemCreateSerializer(many=True, write_only=True)

    class Meta:
        model = TestOrder
        fields = ["laboratory", "patient", "referring_doctor", "priority", "clinical_notes", "items"]

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("At least one test or package must be added to the order.")
        return items

    def create(self, validated_data):
        items_data = validated_data.pop("items")
        validated_data["order_id"] = generate_order_id()
        validated_data["created_by"] = self.context["request"].user

        order = TestOrder.objects.create(**validated_data)
        subtotal = Decimal("0.00")

        for item_data in items_data:
            if item_data["item_type"] == "test":
                test = DiagnosticTest.objects.get(id=item_data["test_id"])
                unit_price = test.price
                TestOrderItem.objects.create(
                    order=order,
                    item_type="test",
                    test=test,
                    quantity=item_data.get("quantity", 1),
                    unit_price=unit_price,
                )
                subtotal += unit_price * item_data.get("quantity", 1)
            else:
                package = TestPackage.objects.get(id=item_data["package_id"])
                unit_price = package.package_price
                TestOrderItem.objects.create(
                    order=order,
                    item_type="package",
                    package=package,
                    quantity=item_data.get("quantity", 1),
                    unit_price=unit_price,
                )
                subtotal += unit_price * item_data.get("quantity", 1)

        order.subtotal = subtotal
        order.total_amount = subtotal
        order.save(update_fields=["subtotal", "total_amount"])
        return order


class TestOrderItemSerializer(serializers.ModelSerializer):
    item_name = serializers.CharField(read_only=True)
    line_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = TestOrderItem
        fields = ["id", "item_type", "test", "package", "item_name", "quantity", "unit_price", "discount", "line_total"]


class TestOrderSerializer(serializers.ModelSerializer):
    items = TestOrderItemSerializer(many=True, read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    patient_id_display = serializers.CharField(source="patient.patient_id", read_only=True)
    doctor_name = serializers.CharField(source="referring_doctor.name", read_only=True, default=None)
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True, default=None)

    class Meta:
        model = TestOrder
        fields = [
            "id",
            "order_id",
            "laboratory",
            "patient",
            "patient_name",
            "patient_id_display",
            "referring_doctor",
            "doctor_name",
            "status",
            "priority",
            "subtotal",
            "discount_amount",
            "total_amount",
            "clinical_notes",
            "cancel_reason",
            "created_by_name",
            "created_at",
            "updated_at",
            "items",
        ]
        read_only_fields = ["id", "order_id", "created_at", "updated_at"]


class TestOrderListSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    patient_id_display = serializers.CharField(source="patient.patient_id", read_only=True)

    class Meta:
        model = TestOrder
        fields = [
            "id",
            "order_id",
            "patient_name",
            "patient_id_display",
            "status",
            "priority",
            "total_amount",
            "created_at",
        ]
