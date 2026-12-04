from django.contrib import admin 
from .models import PickupRequest


@admin.register(PickupRequest)
class PickupRequestAdmin(admin.ModelAdmin):
    list_display = ('resident', 'waste_type', 'preferred_date', 'status', 'collector')
    list_filter = ('status', 'waste_type')

# Register your models here.
