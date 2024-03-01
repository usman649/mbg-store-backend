from rest_framework import serializers
from .models import FAQ, AboutUs, Banner


class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ('id', 'question', 'answer')


class AboutUsSerializer(serializers.ModelSerializer):
    class Meta:
        model = AboutUs
        fields = ('id', 'phone', 'email', 'address', 'telegram', 'facebook',
                  'instagram', 'app_qr_image'
                  )
        

class BannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = ('name', 'link', 'image')

