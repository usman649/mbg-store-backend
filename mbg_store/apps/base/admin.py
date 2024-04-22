from django.contrib import admin

from .models import AboutUs
from .models import FAQ, Visitor, Banner, Partner


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('id', 'is_active')


@admin.register(AboutUs)
class AboutAdmin(admin.ModelAdmin):
    list_display = ('id', 'phone')


@admin.register(Visitor)
class VisitorAdmin(admin.ModelAdmin):
    list_display = ('id', 'ip_address', 'device')
    list_filter = ('created_at',)


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ('id', 'partner_name')
