from django.contrib import admin
from .models import User, OTP


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['id', 'phone_number', 'full_name', 'gender', 'is_active', 'is_verified']
    list_display_links = ['id', 'phone_number']


@admin.register(OTP)
class OtpAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'otp_code', 'otp_key']
