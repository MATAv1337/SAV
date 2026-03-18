"""
SAVtech Solutions — Spare Parts Models (Person 2 — Saad Lakhnati)
Parts catalog, stock management, and parts-repair linking.
Schema designed by Person 1 (Asidah Khalid).
"""

from django.db import models
from django.conf import settings


class PieceDetachee(models.Model):
    """
    Spare part catalog.

    Table: piece_detachee
    Fields: id_piece, reference, description, quantite_stock, seuil_alerte,
            prix_unitaire, fournisseur
    """

    reference = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Référence",
        help_text="Code référence unique de la pièce"
    )
    description = models.TextField(
        verbose_name="Description"
    )
    quantite_stock = models.PositiveIntegerField(
        default=0,
        verbose_name="Quantité en stock"
    )
    seuil_alerte = models.PositiveIntegerField(
        default=5,
        verbose_name="Seuil d'alerte",
        help_text="Alerte envoyée si le stock tombe à ce niveau ou en dessous"
    )
    prix_unitaire = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Prix unitaire (€)"
    )
    fournisseur = models.CharField(
        max_length=200,
        blank=True,
        default='',
        verbose_name="Fournisseur"
    )
    actif = models.BooleanField(
        default=True,
        verbose_name="Pièce active"
    )
    date_creation = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date d'ajout"
    )

    class Meta:
        db_table = 'piece_detachee'
        verbose_name = "Pièce détachée"
        verbose_name_plural = "Pièces détachées"
        ordering = ['reference']
        indexes = [
            models.Index(fields=['reference'], name='idx_piece_reference'),
            models.Index(fields=['quantite_stock'], name='idx_piece_stock'),
        ]

    def __str__(self):
        return f"{self.reference} — {self.description[:50]}"

    @property
    def stock_critique(self):
        """Check if stock is at or below alert threshold."""
        return self.quantite_stock <= self.seuil_alerte


class PieceUtilisee(models.Model):
    """
    Parts used in a repair — Many-to-Many link between repairs and parts.

    Table: piece_utilisee
    Fields: id, id_demande (FK), id_piece (FK), quantite, date_utilisation
    """

    demande = models.ForeignKey(
        'repairs.DemandeReparation',
        on_delete=models.CASCADE,
        related_name='pieces_utilisees',
        verbose_name="Demande de réparation"
    )
    piece = models.ForeignKey(
        PieceDetachee,
        on_delete=models.PROTECT,
        related_name='utilisations',
        verbose_name="Pièce détachée"
    )
    quantite = models.PositiveIntegerField(
        default=1,
        verbose_name="Quantité utilisée"
    )
    date_utilisation = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date d'utilisation"
    )

    class Meta:
        db_table = 'piece_utilisee'
        verbose_name = "Pièce utilisée"
        verbose_name_plural = "Pièces utilisées"
        ordering = ['-date_utilisation']

    def __str__(self):
        return f"{self.piece.reference} x{self.quantite} → {self.demande.numero_ticket}"
