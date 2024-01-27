from rest_framework import serializers
from .models import Store, Product


class StoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Store
        fields = ['id', 'legal_name', 'brand_name', 'description', 'logo', 'customers_count', 'rating', 'rating_count',
                  'view_count']


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'image', 'price', 'description', 'available', 'rating', 'rating_count', 'view_count',
                  'store']


from rest_framework import serializers


class ProductFilterSerializer(serializers.Serializer):
    q = serializers.CharField(required=False)
    category = serializers.CharField(required=False)
    min_price = serializers.FloatField(required=False)
    max_price = serializers.FloatField(required=False)
    rating = serializers.FloatField(required=False)
    store = serializers.CharField(required=False)