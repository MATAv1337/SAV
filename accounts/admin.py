"""SAVtech — Accounts Admin Configuration"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Utilisateur, TokenVerificationEmail


@admin.register(Utilisateur)
class UtilisateurAdmin(BaseUserAdmin):
    list_display = ('email', 'nom', 'prenom', 'role', 'actif', 'email_verifie', 'date_inscription')
    list_filter = ('role', 'actif', 'email_verifie', 'site')
    search_fields = ('email', 'nom', 'prenom', 'telephone')
    ordering = ('-date_inscription',)

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Informations personnelles', {'fields': ('nom', 'prenom', 'telephone')}),
        ('Rôle et statut', {'fields': ('role', 'actif', 'email_verifie', 'site', 'sms_active')}),
        ('Sécurité', {'fields': ('tentatives_connexion', 'date_verrouillage')}),
        ('Permissions Django', {'fields': ('is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'nom', 'prenom', 'role', 'password1', 'password2'),
        }),
    )


@admin.register(TokenVerificationEmail)
class TokenVerificationEmailAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'type_token', 'cree_le', 'expire_le', 'utilise')
    list_filter = ('type_token', 'utilise')
    search_fields = ('utilisateur__email',)
    readonly_fields = ('token', 'cree_le')
