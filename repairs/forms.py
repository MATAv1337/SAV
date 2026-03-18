"""
SAVtech Solutions — Repair Request Forms
"""

from django import forms
from .models import DemandeReparation, PieceJointe
from accounts.models import Utilisateur


class DemandeReparationForm(forms.ModelForm):
    """Form for creating/editing a repair request."""

    class Meta:
        model = DemandeReparation
        fields = [
            'type_appareil', 'marque', 'modele', 'numero_serie',
            'description_panne', 'sous_garantie',
        ]
        widgets = {
            'type_appareil': forms.Select(
                choices=[
                    ('', '— Sélectionnez —'),
                    ('Smartphone', 'Smartphone'),
                    ('Ordinateur portable', 'Ordinateur portable'),
                    ('Ordinateur bureau', 'Ordinateur de bureau'),
                    ('Tablette', 'Tablette'),
                    ('TV', 'Télévision'),
                    ('Console', 'Console de jeu'),
                    ('Imprimante', 'Imprimante'),
                    ('Autre', 'Autre'),
                ],
                attrs={'class': 'form-control', 'id': 'repair-type'}
            ),
            'marque': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Samsung, Apple, HP...',
                'id': 'repair-marque',
            }),
            'modele': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Galaxy S24, MacBook Pro...',
                'id': 'repair-modele',
            }),
            'numero_serie': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Numéro de série (optionnel)',
                'id': 'repair-serie',
            }),
            'description_panne': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Décrivez le problème rencontré...',
                'id': 'repair-description',
            }),
            'sous_garantie': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'id': 'repair-garantie',
            }),
        }


class DemandeDevisForm(forms.ModelForm):
    """Form for admin/technician to set quote amount."""

    class Meta:
        model = DemandeReparation
        fields = ['montant_devis', 'mode_paiement']
        widgets = {
            'montant_devis': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': 'Montant du devis en €',
                'id': 'devis-montant',
            }),
            'mode_paiement': forms.Select(attrs={
                'class': 'form-control',
                'id': 'devis-mode',
            }),
        }


class AffectationTechnicienForm(forms.Form):
    """Form for admin to assign a technician to a repair request."""

    technicien = forms.ModelChoiceField(
        queryset=Utilisateur.objects.filter(role='technicien', actif=True),
        label="Technicien",
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'assign-technicien',
        }),
        empty_label="— Sélectionnez un technicien —"
    )


class PieceJointeForm(forms.ModelForm):
    """Form for uploading file attachments."""

    class Meta:
        model = PieceJointe
        fields = ['fichier']
        widgets = {
            'fichier': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': '.jpg,.jpeg,.png,.pdf',
                'id': 'upload-fichier',
            }),
        }
