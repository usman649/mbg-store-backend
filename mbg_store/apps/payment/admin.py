from django.contrib import admin
from .models import Prepare
from ..abstract.DeletedAtFilter_admins import CustomModelAdmin


# Register your models here.
@admin.register(Prepare)
class PrepareAdmin(CustomModelAdmin):
    list_display = ('id', 'click_trans_id',)
