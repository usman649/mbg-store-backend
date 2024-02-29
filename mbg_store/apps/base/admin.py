from datetime import timedelta, datetime
from django.utils.translation import gettext_lazy as _
from django.contrib import admin
from .models import FAQ, AboutUs
from .models import FAQ, Visitor, Banner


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


admin.site.register(Banner)
