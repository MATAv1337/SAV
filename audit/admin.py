"""SAVtech — Audit Admin Configuration"""

from django.contrib import admin
from .models import JournalAudit


@admin.register(JournalAudit)
class JournalAuditAdmin(admin.ModelAdmin):
    list_display = ('date_heure', 'utilisateur', 'action', 'table_ciblee', 'ip_adresse')
    list_filter = ('action', 'table_ciblee')
    search_fields = ('utilisateur__email', 'details', 'ip_adresse')
    readonly_fields = ('utilisateur', 'action', 'details', 'table_ciblee', 'objet_id',
                       'ip_adresse', 'user_agent', 'date_heure')
    date_hierarchy = 'date_heure'

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
