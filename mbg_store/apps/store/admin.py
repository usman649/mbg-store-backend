from django.contrib import admin
from .models import Store, Product, Order, OrderItem, Category, ProductImage, PromoCode, ProductComment, CommentImage, \
    BasicProduct


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ('id', 'legal_name', 'brand_name', 'customers_count', 'rating', 'view_count')


class ProductImageAdmin(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(BasicProduct)
class BasicProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'is_verified')
    inlines = [ProductImageAdmin]

    def save_model(self, request, obj, form, change):
        all_products = Product.objects.filter(product_id=obj.id)
        try:
            if change:
                all_products.update(
                    name=form.cleaned_data['name'],
                    name_uz=form.cleaned_data['name_uz'],
                    name_ru=form.cleaned_data['name_ru'],
                    category=form.cleaned_data['category'],
                    description=form.cleaned_data['description'],
                    description_uz=form.cleaned_data['description_uz'],
                    description_ru=form.cleaned_data['description_ru'],
                    amount_type=form.cleaned_data['amount_type'],
                    amount_type_uz=form.cleaned_data['amount_type_uz'],
                    amount_type_ru=form.cleaned_data['amount_type_ru']
                )
            obj.save()
        except Exception as e:
            pass


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'store', 'price', 'discount_price', 'available', 'rating', 'view_count', 'is_active')
    exclude = (
        'name', 'name_uz', 'name_ru', 'description', 'description_uz', 'description_ru', 'category', 'amount_type',
        'amount_type_uz', 'amount_type_ru')

    def save_model(self, request, obj, form, change):
        basic_product = BasicProduct.objects.get(id=obj.product_id)
        if basic_product.is_verified:
            obj.name = basic_product.name
            obj.name_uz = basic_product.name_uz
            obj.name_ru = basic_product.name_ru
            obj.description = basic_product.description
            obj.description_uz = basic_product.description_uz
            obj.description_ru = basic_product.description_ru
            obj.category_id = basic_product.category_id
            obj.amount_type = basic_product.amount_type
            obj.amount_type_uz = basic_product.amount_type_uz
            obj.amount_type_ru = basic_product.amount_type_ru

        super().save_model(request, obj, form, change)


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
