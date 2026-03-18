"""SAVtech — Multi-site Admin Configuration"""

from django.contrib import admin
from .models import CentreReparation, TransfertInterSite


@admin.register(CentreReparation)
class CentreReparationAdmin(admin.ModelAdmin):
    list_display = ('nom', 'code', 'ville', 'responsable', 'actif')
    list_filter = ('actif', 'ville')
    search_fields = ('nom', 'code', 'ville')


@admin.register(TransfertInterSite)
class TransfertInterSiteAdmin(admin.ModelAdmin):
    list_display = ('demande', 'centre_origine', 'centre_destination',
                    'statut', 'initie_par', 'date_creation')
    list_filter = ('statut',)
    search_fields = ('demande__numero_ticket',)
    readonly_fields = ('date_creation',)
