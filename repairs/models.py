"""
SAVtech Solutions — Repair Request Models
DemandeReparation: repair requests with auto-generated ticket numbers.
PieceJointe: file attachments (photos/documents).
"""

import os
from datetime import date
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from PIL import Image


def upload_attachment_path(instance, filename):
    """
    Generate upload path for attachments.
    Files stored outside public directory: media/attachments/<year>/<month>/<filename>
    """
    today = date.today()
    return f"attachments/{today.year}/{today.month:02d}/{filename}"


def validate_file_extension(value):
    """Validate file type (JPG, PNG, PDF only)."""
    ext = os.path.splitext(value.name)[1].lower()
    allowed = settings.ALLOWED_UPLOAD_EXTENSIONS
    if ext not in allowed:
        raise ValidationError(
            f"Type de fichier non autorisé ({ext}). "
            f"Types autorisés : {', '.join(allowed)}"
        )


def validate_file_size(value):
    """Validate file size (max 5 MB)."""
    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if value.size > max_size:
        raise ValidationError(
            f"La taille du fichier dépasse la limite de {settings.MAX_UPLOAD_SIZE_MB} Mo."
        )


class DemandeReparation(models.Model):
    """
    Repair Request model.

    Table: demande_reparation
    Auto-generates unique ticket numbers: SAV-YYYYMMDD-XXXX
    """

    # ─── Status Choices ────────────────────────────────────────────────
    RECU = 'Recu'
    EN_COURS = 'En_cours'
    EN_ATTENTE_PIECES = 'En_attente_pieces'
    TERMINE = 'Termine'
    LIVRE = 'Livre'

    STATUT_CHOICES = [
        (RECU, 'Reçu'),
        (EN_COURS, 'En cours'),
        (EN_ATTENTE_PIECES, 'En attente de pièces'),
        (TERMINE, 'Terminé'),
        (LIVRE, 'Livré'),
    ]

    # ─── Payment Mode Choices ──────────────────────────────────────────
    ESPECES = 'especes'
    CARTE = 'carte'
    VIREMENT = 'virement'

    MODE_PAIEMENT_CHOICES = [
        (ESPECES, 'Espèces'),
        (CARTE, 'Carte bancaire'),
        (VIREMENT, 'Virement bancaire'),
    ]

    # ─── Ticket ────────────────────────────────────────────────────────
    numero_ticket = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
        verbose_name="Numéro de ticket",
        help_text="Généré automatiquement : SAV-YYYYMMDD-XXXX"
    )

    # ─── Relationships ─────────────────────────────────────────────────
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='demandes_client',
        verbose_name="Client",
        limit_choices_to={'role': 'client'},
    )
    technicien = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='demandes_technicien',
        verbose_name="Technicien assigné",
        limit_choices_to={'role': 'technicien'},
    )

    # ─── Device Information ────────────────────────────────────────────
    type_appareil = models.CharField(
        max_length=100,
        verbose_name="Type d'appareil",
        help_text="Ex: Smartphone, Ordinateur, Tablette, TV..."
    )
    marque = models.CharField(
        max_length=100,
        verbose_name="Marque",
        help_text="Ex: Samsung, Apple, HP..."
    )
    modele = models.CharField(
        max_length=100,
        verbose_name="Modèle",
        help_text="Ex: Galaxy S24, MacBook Pro..."
    )
    numero_serie = models.CharField(
        max_length=100,
        blank=True,
        default='',
        verbose_name="Numéro de série"
    )
    description_panne = models.TextField(
        verbose_name="Description de la panne",
        help_text="Décrivez le problème rencontré avec l'appareil"
    )

    # ─── Status ────────────────────────────────────────────────────────
    statut = models.CharField(
        max_length=25,
        choices=STATUT_CHOICES,
        default=RECU,
        verbose_name="Statut"
    )

    # ─── Warranty ──────────────────────────────────────────────────────
    sous_garantie = models.BooleanField(
        default=False,
        verbose_name="Sous garantie",
        help_text="Si coché, le montant facturé sera de 0€"
    )

    # ─── Financial ─────────────────────────────────────────────────────
    montant_devis = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Montant du devis (€)"
    )
    montant_final = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Montant final (€)"
    )
    mode_paiement = models.CharField(
        max_length=20,
        choices=MODE_PAIEMENT_CHOICES,
        blank=True,
        default='',
        verbose_name="Mode de paiement"
    )

    # ─── Multi-site ────────────────────────────────────────────────────
    centre = models.ForeignKey(
        'multisite.CentreReparation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='demandes',
        verbose_name="Centre de réparation"
    )

    # ─── Timestamps ────────────────────────────────────────────────────
    date_creation = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de création"
    )
    date_modification = models.DateTimeField(
        auto_now=True,
        verbose_name="Dernière modification"
    )
    date_cloture = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Date de clôture"
    )

    class Meta:
        db_table = 'demande_reparation'
        verbose_name = "Demande de réparation"
        verbose_name_plural = "Demandes de réparation"
        ordering = ['-date_creation']
        indexes = [
            models.Index(fields=['statut'], name='idx_demande_statut'),
            models.Index(fields=['client'], name='idx_demande_client'),
            models.Index(fields=['technicien'], name='idx_demande_technicien'),
            models.Index(fields=['date_creation'], name='idx_demande_date'),
            models.Index(fields=['numero_ticket'], name='idx_demande_ticket'),
        ]

    def __str__(self):
        return f"{self.numero_ticket} — {self.type_appareil} {self.marque} ({self.get_statut_display()})"

    def save(self, *args, **kwargs):
        """Auto-generate ticket number on first save."""
        if not self.numero_ticket:
            self.numero_ticket = self._generate_ticket_number()
        super().save(*args, **kwargs)

    @staticmethod
    def _generate_ticket_number():
        """
        Generate unique ticket: SAV-YYYYMMDD-XXXX
        XXXX is a sequential counter for the day.
        """
        today = date.today()
        prefix = f"SAV-{today.strftime('%Y%m%d')}-"

        # Find the last ticket of today
        last_ticket = DemandeReparation.objects.filter(
            numero_ticket__startswith=prefix
        ).order_by('-numero_ticket').first()

        if last_ticket:
            last_num = int(last_ticket.numero_ticket.split('-')[-1])
            next_num = last_num + 1
        else:
            next_num = 1

        return f"{prefix}{next_num:04d}"


class PieceJointe(models.Model):
    """
    File attachment for repair requests.
    Supports JPG, PNG, PDF files up to 5 MB.
    Photos are auto-resized to max 1200px and thumbnails are generated.
    """

    demande = models.ForeignKey(
        DemandeReparation,
        on_delete=models.CASCADE,
        related_name='pieces_jointes',
        verbose_name="Demande de réparation"
    )
    fichier = models.FileField(
        upload_to=upload_attachment_path,
        validators=[validate_file_extension, validate_file_size],
        verbose_name="Fichier"
    )
    nom_original = models.CharField(
        max_length=255,
        verbose_name="Nom du fichier original"
    )
    type_fichier = models.CharField(
        max_length=10,
        verbose_name="Type de fichier"
    )
    taille = models.PositiveIntegerField(
        verbose_name="Taille en octets"
    )
    miniature = models.ImageField(
        upload_to='thumbnails/',
        null=True,
        blank=True,
        verbose_name="Miniature"
    )
    date_upload = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date d'upload"
    )

    class Meta:
        db_table = 'piece_jointe'
        verbose_name = "Pièce jointe"
        verbose_name_plural = "Pièces jointes"
        ordering = ['-date_upload']

    def __str__(self):
        return f"{self.nom_original} ({self.demande.numero_ticket})"

    def save(self, *args, **kwargs):
        """On save, capture metadata and process images."""
        if self.fichier:
            self.nom_original = self.fichier.name
            self.type_fichier = os.path.splitext(self.fichier.name)[1].lower()
            self.taille = self.fichier.size

        super().save(*args, **kwargs)

        # Process image files (resize + thumbnail)
        if self.type_fichier in ['.jpg', '.jpeg', '.png']:
            self._process_image()

    def _process_image(self):
        """Resize image to max dimension and generate thumbnail."""
        try:
            img = Image.open(self.fichier.path)

            # Resize if larger than max dimension
            max_dim = settings.IMAGE_MAX_DIMENSION
            if img.width > max_dim or img.height > max_dim:
                img.thumbnail((max_dim, max_dim), Image.LANCZOS)
                img.save(self.fichier.path, quality=85)

            # Generate thumbnail
            thumb_size = settings.THUMBNAIL_SIZE
            thumb = img.copy()
            thumb.thumbnail(thumb_size, Image.LANCZOS)

            thumb_dir = os.path.join(settings.MEDIA_ROOT, 'thumbnails')
            os.makedirs(thumb_dir, exist_ok=True)

            thumb_filename = f"thumb_{os.path.basename(self.fichier.name)}"
            thumb_path = os.path.join(thumb_dir, thumb_filename)
            thumb.save(thumb_path, quality=85)

            # Update the thumbnail field without triggering save() again
            PieceJointe.objects.filter(pk=self.pk).update(
                miniature=f"thumbnails/{thumb_filename}"
            )

        except Exception:
            pass  # Don't break if image processing fails
