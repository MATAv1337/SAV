"""
SAVtech Solutions — Tracking Models (Person 2 — Saad Lakhnati)
Status history tracking for repair requests.
Schema designed by Person 1 (Asidah Khalid).
"""

from django.db import models
from django.conf import settings


class HistoriqueStatut(models.Model):
    """
    Status history table — records every status change for a repair request.

    Table: historique_statut
    Fields: id, id_demande, ancien_statut, nouveau_statut, commentaire, id_utilisateur, date_heure
    """

    demande = models.ForeignKey(
        'repairs.DemandeReparation',
        on_delete=models.CASCADE,
        related_name='historique_statuts',
        verbose_name="Demande de réparation"
    )
    ancien_statut = models.CharField(
        max_length=25,
        verbose_name="Ancien statut"
    )
    nouveau_statut = models.CharField(
        max_length=25,
        verbose_name="Nouveau statut"
    )
    commentaire = models.TextField(
        blank=True,
        default='',
        verbose_name="Commentaire du technicien"
    )
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='changements_statut',
        verbose_name="Modifié par"
    )
    date_heure = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date et heure"
    )

    class Meta:
        db_table = 'historique_statut'
        verbose_name = "Historique de statut"
        verbose_name_plural = "Historiques de statuts"
        ordering = ['-date_heure']
        indexes = [
            models.Index(fields=['demande'], name='idx_historique_demande'),
            models.Index(fields=['date_heure'], name='idx_historique_date'),
        ]

    def __str__(self):
        return (f"{self.demande.numero_ticket}: "
                f"{self.ancien_statut} → {self.nouveau_statut} "
                f"({self.date_heure.strftime('%d/%m/%Y %H:%M')})")
