"""
SAVtech Solutions — Multi-site Module
Models for multiple repair centers and inter-site transfers.
"""

from django.db import models
from django.conf import settings


class CentreReparation(models.Model):
    """
    Repair center / site model.
    Supports multiple repair locations with independent management.
    """

    nom = models.CharField(
        max_length=200,
        verbose_name="Nom du centre",
        help_text="Ex: Centre SAVtech Casablanca"
    )
    code = models.CharField(
        max_length=10,
        unique=True,
        verbose_name="Code du centre",
        help_text="Code court unique (ex: CASA, RABAT)"
    )
    adresse = models.TextField(
        verbose_name="Adresse complète"
    )
    ville = models.CharField(
        max_length=100,
        verbose_name="Ville"
    )
    telephone = models.CharField(
        max_length=20,
        blank=True,
        default='',
        verbose_name="Téléphone"
    )
    email = models.EmailField(
        blank=True,
        default='',
        verbose_name="Email du centre"
    )
    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='centres_responsable',
        verbose_name="Responsable du centre",
        limit_choices_to={'role': 'admin'},
    )
    actif = models.BooleanField(
        default=True,
        verbose_name="Centre actif"
    )
    date_creation = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de création"
    )

    class Meta:
        db_table = 'centre_reparation'
        verbose_name = "Centre de réparation"
        verbose_name_plural = "Centres de réparation"
        ordering = ['nom']

    def __str__(self):
        return f"{self.nom} ({self.code})"

    @property
    def nombre_techniciens(self):
        """Count active technicians at this center."""
        return self.utilisateurs.filter(role='technicien', actif=True).count()

    @property
    def nombre_demandes_en_cours(self):
        """Count active repair requests at this center."""
        return self.demandes.exclude(statut__in=['Termine', 'Livre']).count()


class TransfertInterSite(models.Model):
    """
    Inter-site transfer record.
    Tracks when a repair request is transferred between centers.
    """

    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('en_transit', 'En transit'),
        ('recu', 'Reçu'),
        ('annule', 'Annulé'),
    ]

    demande = models.ForeignKey(
        'repairs.DemandeReparation',
        on_delete=models.CASCADE,
        related_name='transferts',
        verbose_name="Demande de réparation"
    )
    centre_origine = models.ForeignKey(
        CentreReparation,
        on_delete=models.PROTECT,
        related_name='transferts_sortants',
        verbose_name="Centre d'origine"
    )
    centre_destination = models.ForeignKey(
        CentreReparation,
        on_delete=models.PROTECT,
        related_name='transferts_entrants',
        verbose_name="Centre de destination"
    )
    motif = models.TextField(
        verbose_name="Motif du transfert",
        help_text="Raison du transfert (pièce indisponible, spécialiste requis...)"
    )
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='en_attente',
        verbose_name="Statut du transfert"
    )
    initie_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='transferts_inities',
        verbose_name="Initié par"
    )
    date_creation = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date d'initiation"
    )
    date_reception = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Date de réception"
    )

    class Meta:
        db_table = 'transfert_inter_site'
        verbose_name = "Transfert inter-site"
        verbose_name_plural = "Transferts inter-sites"
        ordering = ['-date_creation']

    def __str__(self):
        return (f"Transfert {self.demande.numero_ticket}: "
                f"{self.centre_origine.code} → {self.centre_destination.code}")
