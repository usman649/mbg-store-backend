from django.contrib import admin
from .models import Room, Message, Support, SupportFile


class MessageAdmin(admin.TabularInline):
    model = Message
    extra = 1
    exclude = ('user', 'is_answered')


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status')
    inlines = [MessageAdmin]

    def save_model(self, request, obj, form, change):
        obj.is_answered = True
        super().save_model(request, obj, form, change)


class SupportFileAdmin(admin.TabularInline):
    model = SupportFile
    extra = 1


@admin.register(Support)
class SupportAdmin(admin.ModelAdmin):
    list_display = ('id', 'email', 'is_closed')
    inlines = [SupportFileAdmin]


