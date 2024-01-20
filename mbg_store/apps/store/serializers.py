from rest_framework import serializers
from .models import Store


class StoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Store
        fields = ['id', 'legal_name', 'brand_name', 'description', 'logo', 'customers_count', 'rating', 'rating_count',
                  'view_count']
