"""
SAVtech Solutions — Account Forms
Login, Registration, Password Reset, and User Management forms.
"""

from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.conf import settings
from .models import Utilisateur


class LoginForm(forms.Form):
    """Login form with brute-force protection awareness."""

    email = forms.EmailField(
        label="Adresse email",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Entrez votre email',
            'autofocus': True,
            'id': 'login-email',
        })
    )
    password = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Entrez votre mot de passe',
            'id': 'login-password',
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')

        if email and password:
            # Check if user exists and is locked
            try:
                user = Utilisateur.objects.get(email=email)
                if user.est_verrouille:
                    raise forms.ValidationError(
                        "Votre compte est temporairement verrouillé suite à "
                        "plusieurs tentatives échouées. Veuillez réessayer dans 30 minutes."
                    )
            except Utilisateur.DoesNotExist:
                pass  # Don't reveal that the user doesn't exist

            # Attempt authentication
            user = authenticate(email=email, password=password)
            if user is None:
                # Record the failed attempt
                try:
                    existing_user = Utilisateur.objects.get(email=email)
                    existing_user.enregistrer_echec_connexion()
                    remaining = settings.MAX_LOGIN_ATTEMPTS - existing_user.tentatives_connexion
                    if remaining > 0:
                        raise forms.ValidationError(
                            f"Email ou mot de passe incorrect. "
                            f"Il vous reste {remaining} tentative(s)."
                        )
                    else:
                        raise forms.ValidationError(
                            "Votre compte a été verrouillé suite à trop de tentatives échouées. "
                            "Veuillez réessayer dans 30 minutes."
                        )
                except Utilisateur.DoesNotExist:
                    raise forms.ValidationError(
                        "Email ou mot de passe incorrect."
                    )
            elif not user.actif:
                raise forms.ValidationError(
                    "Votre compte a été désactivé. Contactez l'administrateur."
                )
            elif not user.email_verifie and user.role == Utilisateur.CLIENT:
                raise forms.ValidationError(
                    "Veuillez vérifier votre adresse email avant de vous connecter."
                )
            else:
                cleaned_data['user'] = user

        return cleaned_data


class ClientRegistrationForm(forms.ModelForm):
    """Public registration form for clients."""

    password1 = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Créez un mot de passe',
            'id': 'reg-password1',
        }),
        validators=[validate_password],
    )
    password2 = forms.CharField(
        label="Confirmer le mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirmez votre mot de passe',
            'id': 'reg-password2',
        }),
    )

    class Meta:
        model = Utilisateur
        fields = ['nom', 'prenom', 'email', 'telephone']
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de famille',
                'id': 'reg-nom',
            }),
            'prenom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Prénom',
                'id': 'reg-prenom',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Adresse email',
                'id': 'reg-email',
            }),
            'telephone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Numéro de téléphone (optionnel)',
                'id': 'reg-telephone',
            }),
        }

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError(
                "Les mots de passe ne correspondent pas."
            )
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        user.role = Utilisateur.CLIENT
        user.email_verifie = False
        if commit:
            user.save()
        return user


class AdminCreateUserForm(forms.ModelForm):
    """
    Form for administrators to create Technician/Admin accounts.
    Client registration is through the public form.
    """

    password1 = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'id': 'create-password1',
        }),
        validators=[validate_password],
    )
    password2 = forms.CharField(
        label="Confirmer",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'id': 'create-password2',
        }),
    )

    class Meta:
        model = Utilisateur
        fields = ['nom', 'prenom', 'email', 'telephone', 'role', 'site']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'id': 'create-nom'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'id': 'create-prenom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'id': 'create-email'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'id': 'create-telephone'}),
            'role': forms.Select(attrs={'class': 'form-control', 'id': 'create-role'},
                                 choices=[
                                     ('technicien', 'Technicien'),
                                     ('admin', 'Administrateur'),
                                 ]),
            'site': forms.Select(attrs={'class': 'form-control', 'id': 'create-site'}),
        }

    def clean_role(self):
        role = self.cleaned_data.get('role')
        if role == Utilisateur.CLIENT:
            raise forms.ValidationError(
                "Les clients s'inscrivent via le formulaire public."
            )
        return role

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Les mots de passe ne correspondent pas.")
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        user.email_verifie = True  # Admin-created accounts are pre-verified
        user.actif = True
        if commit:
            user.save()
        return user


class PasswordResetRequestForm(forms.Form):
    """Form to request a password reset link."""

    email = forms.EmailField(
        label="Adresse email",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Entrez votre adresse email',
            'id': 'reset-email',
        })
    )


class PasswordResetConfirmForm(forms.Form):
    """Form to set a new password using a reset token."""

    password1 = forms.CharField(
        label="Nouveau mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nouveau mot de passe',
            'id': 'new-password1',
        }),
        validators=[validate_password],
    )
    password2 = forms.CharField(
        label="Confirmer",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirmez le mot de passe',
            'id': 'new-password2',
        }),
    )

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Les mots de passe ne correspondent pas.")
        return password2


class ProfileForm(forms.ModelForm):
    """User profile edit form."""

    class Meta:
        model = Utilisateur
        fields = ['nom', 'prenom', 'telephone', 'sms_active']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'id': 'profile-nom'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'id': 'profile-prenom'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'id': 'profile-telephone'}),
            'sms_active': forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'profile-sms'}),
        }
