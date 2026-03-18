"""
SAVtech Solutions — Invoicing Models (Person 2 — Saad Lakhnati)
Invoice generation and warranty handling.
Schema designed by Person 1 (Asidah Khalid).
"""

from django.db import models
from django.conf import settings


class Facture(models.Model):
    """
    Invoice model — auto-generated when repair status reaches 'Terminé'.

    Table: facture
    Fields: id, id_demande, numero_facture, date_emission, montant_ht,
            tva, montant_ttc, statut_paiement, fichier_pdf
    """

    STATUT_PAIEMENT_CHOICES = [
        ('en_attente', 'En attente'),
        ('paye', 'Payé'),
        ('annule', 'Annulé'),
        ('rembourse', 'Remboursé'),
    ]

    demande = models.OneToOneField(
        'repairs.DemandeReparation',
        on_delete=models.CASCADE,
        related_name='facture',
        verbose_name="Demande de réparation"
    )
    numero_facture = models.CharField(
        max_length=20,
        unique=True,
        verbose_name="Numéro de facture",
        help_text="Généré automatiquement : FAC-YYYYMMDD-XXXX"
    )
    date_emission = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date d'émission"
    )
    montant_ht = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Montant HT (€)"
    )
    tva = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=20.00,
        verbose_name="TVA (%)"
    )
    montant_ttc = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Montant TTC (€)"
    )
    statut_paiement = models.CharField(
        max_length=20,
        choices=STATUT_PAIEMENT_CHOICES,
        default='en_attente',
        verbose_name="Statut de paiement"
    )
    fichier_pdf = models.FileField(
        upload_to='invoices/',
        null=True,
        blank=True,
        verbose_name="Fichier PDF"
    )

    class Meta:
        db_table = 'facture'
        verbose_name = "Facture"
        verbose_name_plural = "Factures"
        ordering = ['-date_emission']
        indexes = [
            models.Index(fields=['numero_facture'], name='idx_facture_numero'),
            models.Index(fields=['statut_paiement'], name='idx_facture_statut'),
            models.Index(fields=['date_emission'], name='idx_facture_date'),
        ]

    def __str__(self):
        return f"{self.numero_facture} — {self.montant_ttc}€ ({self.get_statut_paiement_display()})"
