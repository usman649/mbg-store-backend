from django.contrib import admin
from .models import Store, Product, Order, OrderItem, Category, ProductImage, PromoCode, ProductComment, CommentImage


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ('id', 'legal_name', 'brand_name', 'customers_count', 'rating', 'view_count')


class ProductImageAdmin(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'store', 'price', 'discount_price', 'available', 'rating', 'view_count', 'is_active')
    inlines = [ProductImageAdmin]


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'type', 'total_price', 'status')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'product', 'quantity')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')


@admin.register(PromoCode)
class PromoCode(admin.ModelAdmin):
    list_display = ('id', 'promocode', 'discount', 'start_date', 'end_date', 'active')


@admin.register(ProductComment)
class ProductComment(admin.ModelAdmin):
    list_display = ('id', 'product', 'rating', 'comment')


@admin.register(CommentImage)
class ProductComment(admin.ModelAdmin):
    list_display = ('id', 'comment', 'image')
