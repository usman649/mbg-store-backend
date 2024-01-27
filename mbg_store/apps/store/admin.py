from django.contrib import admin
from .models import Store, Product, Order, OrderItem, Category


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ('id', 'legal_name', 'brand_name', 'customers_count', 'rating', 'view_count')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'store', 'price', 'available', 'rating', 'view_count', 'is_active')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'type', 'total_price', 'status')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'product', 'quantity')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
