from rest_framework import serializers
from .models import ShippingAddress


class ShippingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingAddress
        fields = ('id', 'user', 'address_name', 'address', 'entrance',
                  'floor', 'apartment', 'latitude', 'longitude', 'main_address')

    def create(self, validated_data):
        if validated_data['main_address']:
            main_address = ShippingAddress.objects.filter(main_address=True).first()
            if main_address:
                main_address.main_address = False
                main_address.save(update_fields=['main_address'])
        return super(ShippingCreateSerializer, self).create(validated_data)


class ShippingSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingAddress
        fields = ('id', 'address_name', 'address', 'entrance',
                  'floor', 'apartment', 'latitude', 'longitude', 'main_address')
