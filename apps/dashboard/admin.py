from django.contrib import admin

from apps.abstract.DeletedAtFilter_admins import CustomModelAdmin
from apps.store.models import ProductSet, ProductSetItem


@admin.register(ProductSet)
class ProductSetAdmin(CustomModelAdmin):
    list_display = ('name', 'description', 'created_at', 'updated_at')
    search_fields = ('name',)

@admin.register(ProductSetItem)
class ProductSetItemAdmin(CustomModelAdmin):
    list_display = ('product_set', 'product', 'quantity', 'created_at')
    search_fields = ('product_set__name',)