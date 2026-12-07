from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number')
    list_select_related = ('user',)
    search_fields = ('user__username', 'user__email', 'phone_number')
    readonly_fields = ('user',)
