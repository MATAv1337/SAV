"""SAVtech — Repairs Admin Configuration"""

from django.contrib import admin
from .models import DemandeReparation, PieceJointe


class PieceJointeInline(admin.TabularInline):
    model = PieceJointe
    extra = 0
    readonly_fields = ('nom_original', 'type_fichier', 'taille', 'date_upload')


@admin.register(DemandeReparation)
class DemandeReparationAdmin(admin.ModelAdmin):
    list_display = ('numero_ticket', 'client', 'technicien', 'type_appareil',
                    'marque', 'statut', 'date_creation')
    list_filter = ('statut', 'type_appareil', 'sous_garantie', 'centre')
    search_fields = ('numero_ticket', 'client__email', 'client__nom',
                     'technicien__nom', 'description_panne')
    readonly_fields = ('numero_ticket', 'date_creation', 'date_modification')
    date_hierarchy = 'date_creation'
    inlines = [PieceJointeInline]

    fieldsets = (
        ('Ticket', {'fields': ('numero_ticket', 'statut')}),
        ('Personnes', {'fields': ('client', 'technicien', 'centre')}),
        ('Appareil', {'fields': ('type_appareil', 'marque', 'modele',
                                  'numero_serie', 'description_panne')}),
        ('Financier', {'fields': ('sous_garantie', 'montant_devis',
                                   'montant_final', 'mode_paiement')}),
        ('Dates', {'fields': ('date_creation', 'date_modification', 'date_cloture')}),
    )
