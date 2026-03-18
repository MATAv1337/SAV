"""
SAVtech Solutions — Audit Middleware
Automatically logs login/logout events to JournalAudit.
"""

from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.dispatch import receiver
from .models import JournalAudit


class AuditMiddleware:
    """
    Middleware that attaches the current request to signal handlers
    so we can log IP and user-agent on login/logout.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        # Connect signals once
        self._connect_signals()

    def __call__(self, request):
        # Store request in thread-local-like attribute for signal handlers
        request._audit_middleware = True
        response = self.get_response(request)
        return response

    def _connect_signals(self):
        """Connect Django auth signals to our audit logging."""
        pass  # Signals are connected via @receiver decorators below


@receiver(user_logged_in)
def audit_user_login(sender, request, user, **kwargs):
    """Log successful login."""
    JournalAudit.log(
        request,
        action='connexion',
        details=f"Connexion réussie pour {user.email}",
        table_ciblee='utilisateur',
        objet_id=user.pk,
    )


@receiver(user_logged_out)
def audit_user_logout(sender, request, user, **kwargs):
    """Log logout."""
    if user:
        JournalAudit.log(
            request,
            action='deconnexion',
            details=f"Déconnexion de {user.email}",
            table_ciblee='utilisateur',
            objet_id=user.pk,
        )


@receiver(user_login_failed)
def audit_user_login_failed(sender, credentials, request, **kwargs):
    """Log failed login attempt."""
    email = credentials.get('email', credentials.get('username', 'inconnu'))
    JournalAudit.log(
        request,
        action='echec_connexion',
        details=f"Tentative de connexion échouée pour {email}",
        table_ciblee='utilisateur',
    )
