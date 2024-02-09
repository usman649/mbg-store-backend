from django.contrib import admin
from .models import FAQ, AboutUs


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('id', 'is_active')


@admin.register(AboutUs)
class AboutAdmin(admin.ModelAdmin):
    list_display = ('id', 'phone')
