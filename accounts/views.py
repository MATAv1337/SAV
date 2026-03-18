"""
SAVtech Solutions — Account Views
Login, logout, registration, email verification, password reset,
role-based redirect, profile management, and admin user creation.
"""

import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.template.loader import render_to_string
from django.http import HttpResponseForbidden

from .models import Utilisateur, TokenVerificationEmail
from .forms import (
    LoginForm,
    ClientRegistrationForm,
    AdminCreateUserForm,
    PasswordResetRequestForm,
    PasswordResetConfirmForm,
    ProfileForm,
)
from .decorators import admin_required


# ─── Login ─────────────────────────────────────────────────────────────────────

def login_view(request):
    """
    Login view with brute-force protection.
    On success: reset attempts, set role-based session duration, redirect.
    On failure: increment attempts, lock if threshold exceeded.
    """
    if request.user.is_authenticated:
        return redirect('accounts:role_redirect')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            # Reset failed attempts
            user.reinitialiser_tentatives()
            # Login the user
            login(request, user)
            # Set role-specific session duration
            session_duration = settings.SESSION_DURATIONS.get(
                user.role,
                settings.SESSION_COOKIE_AGE
            )
            request.session.set_expiry(session_duration)

            messages.success(request, f"Bienvenue, {user.nom_complet} !")
            return redirect('accounts:role_redirect')
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


# ─── Logout ────────────────────────────────────────────────────────────────────

def logout_view(request):
    """Logout and redirect to login page."""
    logout(request)
    messages.info(request, "Vous avez été déconnecté avec succès.")
    return redirect('accounts:login')


# ─── Role-Based Redirect ──────────────────────────────────────────────────────

@login_required
def role_redirect_view(request):
    """
    After login, redirect the user based on their role:
    - Admin → /admin/dashboard
    - Technician → /technicien/interventions
    - Client → /client/mes-demandes
    """
    user = request.user
    if user.is_admin:
        return redirect('dashboard:admin_dashboard')
    elif user.is_technicien:
        return redirect('repairs:technicien_list')
    elif user.is_client:
        return redirect('repairs:client_list')
    else:
        return redirect('accounts:login')


# ─── Client Registration ──────────────────────────────────────────────────────

def register_view(request):
    """
    Public client registration with email verification.
    After registration, sends a verification email with a UUID4 token (valid 24h).
    """
    if request.user.is_authenticated:
        return redirect('accounts:role_redirect')

    if request.method == 'POST':
        form = ClientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Generate email verification token
            token = uuid.uuid4()
            expire_time = timezone.now() + timezone.timedelta(hours=24)
            TokenVerificationEmail.objects.create(
                utilisateur=user,
                token=token,
                type_token='email_verification',
                expire_le=expire_time,
            )
            # Send verification email
            verification_url = request.build_absolute_uri(
                f'/accounts/verify-email/{token}/'
            )
            try:
                send_mail(
                    subject="SAVtech — Vérification de votre adresse email",
                    message=f"Bonjour {user.prenom},\n\n"
                            f"Veuillez cliquer sur le lien suivant pour vérifier votre email :\n"
                            f"{verification_url}\n\n"
                            f"Ce lien est valable 24 heures.\n\n"
                            f"L'équipe SAVtech Solutions",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=True,
                )
            except Exception:
                pass  # Email sending failure shouldn't block registration

            messages.success(
                request,
                "Inscription réussie ! Un email de vérification a été envoyé à votre adresse."
            )
            return redirect('accounts:login')
    else:
        form = ClientRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


# ─── Email Verification ───────────────────────────────────────────────────────

def verify_email_view(request, token):
    """Verify email using the UUID4 token."""
    token_obj = get_object_or_404(
        TokenVerificationEmail,
        token=token,
        type_token='email_verification',
    )

    if not token_obj.est_valide:
        messages.error(
            request,
            "Ce lien de vérification est expiré ou a déjà été utilisé."
        )
        return redirect('accounts:login')

    # Mark email as verified
    user = token_obj.utilisateur
    user.email_verifie = True
    user.save(update_fields=['email_verifie'])

    # Mark token as used
    token_obj.utilise = True
    token_obj.save(update_fields=['utilise'])

    messages.success(
        request,
        "Votre adresse email a été vérifiée avec succès ! Vous pouvez maintenant vous connecter."
    )
    return redirect('accounts:login')


# ─── Password Reset Request ───────────────────────────────────────────────────

def password_reset_request_view(request):
    """
    Send a password reset link via email.
    Token is UUID4, valid for 1 hour, single-use.
    """
    if request.method == 'POST':
        form = PasswordResetRequestForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            try:
                user = Utilisateur.objects.get(email=email)
                # Generate reset token
                token = uuid.uuid4()
                expire_time = timezone.now() + timezone.timedelta(hours=1)
                TokenVerificationEmail.objects.create(
                    utilisateur=user,
                    token=token,
                    type_token='password_reset',
                    expire_le=expire_time,
                )
                # Send reset email
                reset_url = request.build_absolute_uri(
                    f'/accounts/password-reset/{token}/'
                )
                send_mail(
                    subject="SAVtech — Réinitialisation de votre mot de passe",
                    message=f"Bonjour {user.prenom},\n\n"
                            f"Cliquez sur le lien suivant pour réinitialiser votre mot de passe :\n"
                            f"{reset_url}\n\n"
                            f"Ce lien est valable 1 heure.\n\n"
                            f"Si vous n'avez pas demandé cette réinitialisation, ignorez cet email.\n\n"
                            f"L'équipe SAVtech Solutions",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=True,
                )
            except Utilisateur.DoesNotExist:
                pass  # Don't reveal that the email doesn't exist

            # Always show success (security: don't reveal if email exists)
            messages.success(
                request,
                "Si un compte existe avec cette adresse email, "
                "un lien de réinitialisation a été envoyé."
            )
            return redirect('accounts:login')
    else:
        form = PasswordResetRequestForm()

    return render(request, 'accounts/password_reset_request.html', {'form': form})


# ─── Password Reset Confirm ───────────────────────────────────────────────────

def password_reset_confirm_view(request, token):
    """Set a new password using the reset token."""
    token_obj = get_object_or_404(
        TokenVerificationEmail,
        token=token,
        type_token='password_reset',
    )

    if not token_obj.est_valide:
        messages.error(
            request,
            "Ce lien de réinitialisation est expiré ou a déjà été utilisé."
        )
        return redirect('accounts:login')

    if request.method == 'POST':
        form = PasswordResetConfirmForm(request.POST)
        if form.is_valid():
            user = token_obj.utilisateur
            user.set_password(form.cleaned_data['password1'])
            user.reinitialiser_tentatives()  # Also unlock if locked
            user.save()

            # Mark token as used
            token_obj.utilise = True
            token_obj.save(update_fields=['utilise'])

            messages.success(
                request,
                "Votre mot de passe a été réinitialisé avec succès !"
            )
            return redirect('accounts:login')
    else:
        form = PasswordResetConfirmForm()

    return render(request, 'accounts/password_reset_confirm.html', {
        'form': form,
        'token': token,
    })


# ─── Profile ──────────────────────────────────────────────────────────────────

@login_required
def profile_view(request):
    """View and edit user profile."""
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès.")
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form})


# ─── Admin: Create User ───────────────────────────────────────────────────────

@admin_required
def admin_create_user_view(request):
    """Admin-only view to create Technician or Admin accounts."""
    if request.method == 'POST':
        form = AdminCreateUserForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(
                request,
                f"L'utilisateur {user.nom_complet} ({user.get_role_display()}) "
                f"a été créé avec succès."
            )
            return redirect('accounts:admin_user_list')
    else:
        form = AdminCreateUserForm()

    return render(request, 'accounts/admin_create_user.html', {'form': form})


# ─── Admin: User List ─────────────────────────────────────────────────────────

@admin_required
def admin_user_list_view(request):
    """Admin-only view: list all users with filters."""
    role_filter = request.GET.get('role', '')
    users = Utilisateur.objects.all()
    if role_filter:
        users = users.filter(role=role_filter)

    return render(request, 'accounts/admin_user_list.html', {
        'users': users,
        'current_filter': role_filter,
    })


# ─── Access Denied ─────────────────────────────────────────────────────────────

def access_denied_view(request):
    """Display an access denied page."""
    return render(request, 'accounts/access_denied.html', status=403)
