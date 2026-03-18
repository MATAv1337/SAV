"""
SAVtech Solutions — Notification Models (Person 2 — Saad Lakhnati)
Email and SMS notification tracking.
Schema designed by Person 1 (Asidah Khalid).
"""

from django.db import models
from django.conf import settings


class Notification(models.Model):
    """
    Notification tracking table.

    Table: notification
    Fields: id, id_utilisateur, type (email/SMS), message, statut_envoi, date_envoi
    """

    TYPE_CHOICES = [
        ('email', 'Email'),
        ('sms', 'SMS'),
    ]

    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('envoye', 'Envoyé'),
        ('echec', 'Échec'),
    ]

    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name="Destinataire"
    )
    type_notification = models.CharField(
        max_length=10,
        choices=TYPE_CHOICES,
        verbose_name="Type"
    )
    sujet = models.CharField(
        max_length=255,
        blank=True,
        default='',
        verbose_name="Sujet"
    )
    message = models.TextField(
        verbose_name="Contenu du message"
    )
    statut_envoi = models.CharField(
        max_length=15,
        choices=STATUT_CHOICES,
        default='en_attente',
        verbose_name="Statut d'envoi"
    )
    demande = models.ForeignKey(
        'repairs.DemandeReparation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
        verbose_name="Demande liée"
    )
    date_envoi = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date d'envoi"
    )
    erreur = models.TextField(
        blank=True,
        default='',
        verbose_name="Détail erreur"
    )

    class Meta:
        db_table = 'notification'
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ['-date_envoi']
        indexes = [
            models.Index(fields=['utilisateur'], name='idx_notif_utilisateur'),
            models.Index(fields=['type_notification'], name='idx_notif_type'),
            models.Index(fields=['statut_envoi'], name='idx_notif_statut'),
        ]

    def __str__(self):
        return f"{self.get_type_notification_display()} → {self.utilisateur.email} ({self.get_statut_envoi_display()})"
