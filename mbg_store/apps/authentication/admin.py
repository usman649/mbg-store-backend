from django.contrib import admin
from django import forms
from apps.store.models import Product
from .models import User, OTP


class UserAdminForm(forms.ModelForm):
    class Meta:
        model = User
        fields = '__all__'

    class UserAdminForm(forms.ModelForm):
        class Meta:
            model = User
            fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        instance = kwargs.get('instance')
        if instance:
            if instance.featured_products:
                featured_products = Product.objects.filter(id__in=instance.featured_products.all())
            else:
                featured_products = []
        else:
            featured_products = None

        self.fields['featured_products'] = forms.ModelMultipleChoiceField(queryset=featured_products, required=False)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['id', 'phone_number', 'full_name', 'gender', 'is_active', 'is_verified']
    list_display_links = ['id', 'phone_number']
    form = UserAdminForm


@admin.register(OTP)
class OtpAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'otp_code', 'otp_key']
