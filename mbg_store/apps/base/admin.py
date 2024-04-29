from django.contrib import admin

from .models import AboutUs
from .models import FAQ, Visitor, Banner, Partner
from ..abstract.DeletedAtFilter_admins import CustomModelAdmin


@admin.register(FAQ)
class FAQAdmin(CustomModelAdmin):
    list_display = ('id', 'is_active')


@admin.register(AboutUs)
class AboutAdmin(CustomModelAdmin):
    list_display = ('id', 'phone')


@admin.register(Visitor)
class VisitorAdmin(CustomModelAdmin):
    list_display = ('id', 'ip_address', 'device')
    list_filter = ('created_at',)


@admin.register(Banner)
class BannerAdmin(CustomModelAdmin):
    list_display = ('id', 'name')


@admin.register(Partner)
class PartnerAdmin(CustomModelAdmin):
    list_display = ('id', 'partner_name')
