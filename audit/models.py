"""
SAVtech Solutions — Audit Models
JournalAudit: logs all sensitive actions with user, action, IP, user-agent, timestamp.
"""

from django.db import models
from django.conf import settings


class JournalAudit(models.Model):
    """
    Audit log table — records every sensitive action in the system.

    Table: journal_audit
    Fields: id, id_utilisateur, action, table_ciblee, ip_adresse, user_agent, date_heure
    """

    ACTION_CHOICES = [
        ('connexion', 'Connexion'),
        ('deconnexion', 'Déconnexion'),
        ('echec_connexion', 'Échec de connexion'),
        ('inscription', 'Inscription'),
        ('verification_email', 'Vérification email'),
        ('reset_password', 'Réinitialisation mot de passe'),
        ('creation_demande', 'Création de demande'),
        ('modification_demande', 'Modification de demande'),
        ('changement_statut', 'Changement de statut'),
        ('affectation_technicien', 'Affectation technicien'),
        ('generation_facture', 'Génération de facture'),
        ('creation_utilisateur', 'Création utilisateur'),
        ('modification_utilisateur', 'Modification utilisateur'),
        ('suppression', 'Suppression'),
        ('export_donnees', 'Export de données'),
        ('transfert_site', 'Transfert inter-site'),
        ('autre', 'Autre'),
    ]

    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='journal_audit',
        verbose_name="Utilisateur"
    )
    action = models.CharField(
        max_length=50,
        choices=ACTION_CHOICES,
        verbose_name="Action effectuée"
    )
    details = models.TextField(
        blank=True,
        default='',
        verbose_name="Détails supplémentaires",
        help_text="Description détaillée de l'action"
    )
    table_ciblee = models.CharField(
        max_length=100,
        blank=True,
        default='',
        verbose_name="Table ciblée",
        help_text="Nom de la table de base de données concernée"
    )
    objet_id = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="ID de l'objet concerné"
    )
    ip_adresse = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name="Adresse IP"
    )
    user_agent = models.TextField(
        blank=True,
        default='',
        verbose_name="User-Agent"
    )
    date_heure = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date et heure"
    )

    class Meta:
        db_table = 'journal_audit'
        verbose_name = "Entrée d'audit"
        verbose_name_plural = "Journal d'audit"
        ordering = ['-date_heure']
        indexes = [
            models.Index(fields=['action'], name='idx_audit_action'),
            models.Index(fields=['utilisateur'], name='idx_audit_utilisateur'),
            models.Index(fields=['date_heure'], name='idx_audit_date'),
            models.Index(fields=['table_ciblee'], name='idx_audit_table'),
        ]

    def __str__(self):
        user_str = self.utilisateur.email if self.utilisateur else "Anonyme"
        return f"[{self.date_heure.strftime('%Y-%m-%d %H:%M')}] {user_str} — {self.get_action_display()}"

    @classmethod
    def log(cls, request, action, details='', table_ciblee='', objet_id=None):
        """
        Convenience method to create an audit log entry.

        Usage:
            JournalAudit.log(request, 'connexion', 'Connexion réussie')
            JournalAudit.log(request, 'creation_demande', 'Ticket SAV-20260318-0001',
                             table_ciblee='demande_reparation', objet_id=42)
        """
        return cls.objects.create(
            utilisateur=request.user if request.user.is_authenticated else None,
            action=action,
            details=details,
            table_ciblee=table_ciblee,
            objet_id=objet_id,
            ip_adresse=cls._get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
        )

    @staticmethod
    def _get_client_ip(request):
        """Extract client IP, handling reverse proxies (Nginx)."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')
