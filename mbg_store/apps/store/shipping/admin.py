from django.contrib import admin
from .models import ShippingAddress


@admin.register(ShippingAddress)
class ShippingAddressAdmin(admin.ModelAdmin):
    list_display = ('id', 'address_name', 'address', 'main_address')
    list_display_links = ('id', 'address_name')
