from rest_framework import serializers

from apps.store.models import ProductSet, ProductSetItem


class ProductSetItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductSetItem
        fields = ("id", "product", "quantity")
        read_only_fields = ("id",)


class ProductSetSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = ProductSet
        fields = (
            "id",
            "store",
            "name",
            "description",
            "image",
            "price",
            "discount",
            "discount_price",
            "is_active",
        )
        read_only_fields = ("id", "discount_price")