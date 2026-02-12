from django.contrib import admin
from .models import Registrant

@admin.register(Registrant)
class RegistrantAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'first_name',
        'last_name',
        'contact',
        'status',
        'occupation',
        'submitted_at',
    )
    list_filter = ('status', 'occupation', 'submitted_at')
    search_fields = ('first_name', 'last_name', 'contact')
    readonly_fields = ('submitted_at',)