from django.contrib import admin
from django.contrib.auth import get_user_model

from .models import PickupRequest
from .roles import COLLECTOR_GROUP

User = get_user_model()


@admin.register(PickupRequest)
class PickupRequestAdmin(admin.ModelAdmin):
    list_display = ('resident', 'waste_type', 'preferred_date', 'status', 'collector')
    list_filter = ('status', 'waste_type')

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'collector':
            kwargs['queryset'] = User.objects.filter(groups__name=COLLECTOR_GROUP)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def save_model(self, request, obj, form, change):
        if obj.collector and obj.status == 'pending':
            obj.status = 'assigned'
        elif not obj.collector and obj.status == 'assigned':
            obj.status = 'pending'
        super().save_model(request, obj, form, change)