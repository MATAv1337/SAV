"""
SAVtech Solutions — Accounts Models
Custom User model (Utilisateur) with role-based access control.
Roles: Administrateur, Technicien, Client
"""

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models
from django.utils import timezone
from django.conf import settings


class UtilisateurManager(BaseUserManager):
    """Custom manager for Utilisateur model."""

    def create_user(self, email, password=None, **extra_fields):
        """Create and return a regular user with an email and password."""
        if not email:
            raise ValueError("L'adresse email est obligatoire.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """Create and return a superuser."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', Utilisateur.ADMIN)
        extra_fields.setdefault('actif', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Le superuser doit avoir is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Le superuser doit avoir is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class Utilisateur(AbstractBaseUser, PermissionsMixin):
    """
    Custom User model for SAVtech Solutions.
    Uses email as the unique identifier instead of username.

    Table: Utilisateur
    Fields: id, nom, prenom, email, password_hash, role, telephone,
            date_inscription, actif, tentatives_connexion, date_verrouillage
    """

    # ─── Role Choices ──────────────────────────────────────────────────
    ADMIN = 'admin'
    TECHNICIEN = 'technicien'
    CLIENT = 'client'

    ROLE_CHOICES = [
        (ADMIN, 'Administrateur'),
        (TECHNICIEN, 'Technicien'),
        (CLIENT, 'Client'),
    ]

    # ─── Personal Information ──────────────────────────────────────────
    nom = models.CharField(
        max_length=100,
        verbose_name="Nom de famille",
        help_text="Nom de famille de l'utilisateur"
    )
    prenom = models.CharField(
        max_length=100,
        verbose_name="Prénom",
        help_text="Prénom de l'utilisateur"
    )
    email = models.EmailField(
        unique=True,
        verbose_name="Adresse email",
        help_text="Adresse email unique utilisée pour la connexion"
    )
    telephone = models.CharField(
        max_length=20,
        blank=True,
        default='',
        verbose_name="Téléphone",
        help_text="Numéro de téléphone (pour SMS)"
    )

    # ─── Role & Status ─────────────────────────────────────────────────
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=CLIENT,
        verbose_name="Rôle",
        help_text="Rôle de l'utilisateur dans le système"
    )
    actif = models.BooleanField(
        default=True,
        verbose_name="Compte actif",
        help_text="Indique si le compte est actif"
    )
    email_verifie = models.BooleanField(
        default=False,
        verbose_name="Email vérifié",
        help_text="Indique si l'adresse email a été vérifiée"
    )

    # ─── Brute-Force Protection ────────────────────────────────────────
    tentatives_connexion = models.PositiveIntegerField(
        default=0,
        verbose_name="Tentatives de connexion échouées",
        help_text="Nombre de tentatives de connexion échouées consécutives"
    )
    date_verrouillage = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Date de verrouillage",
        help_text="Date et heure du verrouillage du compte"
    )

    # ─── SMS Preferences (for Person 2 — Notifications) ───────────────
    sms_active = models.BooleanField(
        default=False,
        verbose_name="Notifications SMS actives",
        help_text="Le client peut activer/désactiver les SMS depuis son profil"
    )

    # ─── Multi-site (for Person 1 — Multi-site) ───────────────────────
    site = models.ForeignKey(
        'multisite.CentreReparation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='utilisateurs',
        verbose_name="Centre de réparation",
        help_text="Centre de réparation auquel l'utilisateur est rattaché"
    )

    # ─── Timestamps ────────────────────────────────────────────────────
    date_inscription = models.DateTimeField(
        default=timezone.now,
        verbose_name="Date d'inscription"
    )

    # ─── Django Auth Fields ────────────────────────────────────────────
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    objects = UtilisateurManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nom', 'prenom']

    class Meta:
        db_table = 'utilisateur'
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
        ordering = ['-date_inscription']
        indexes = [
            models.Index(fields=['role'], name='idx_utilisateur_role'),
            models.Index(fields=['email'], name='idx_utilisateur_email'),
            models.Index(fields=['actif'], name='idx_utilisateur_actif'),
        ]

    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.get_role_display()})"

    @property
    def nom_complet(self):
        """Return full name."""
        return f"{self.prenom} {self.nom}"

    @property
    def est_verrouille(self):
        """Check if the account is currently locked due to brute-force."""
        if self.date_verrouillage is None:
            return False
        lockout_duration = timezone.timedelta(
            seconds=settings.ACCOUNT_LOCKOUT_DURATION
        )
        return timezone.now() < self.date_verrouillage + lockout_duration

    def enregistrer_echec_connexion(self):
        """Record a failed login attempt. Lock account if threshold exceeded."""
        self.tentatives_connexion += 1
        if self.tentatives_connexion >= settings.MAX_LOGIN_ATTEMPTS:
            self.date_verrouillage = timezone.now()
        self.save(update_fields=['tentatives_connexion', 'date_verrouillage'])

    def reinitialiser_tentatives(self):
        """Reset failed attempts after successful login."""
        self.tentatives_connexion = 0
        self.date_verrouillage = None
        self.save(update_fields=['tentatives_connexion', 'date_verrouillage'])

    @property
    def is_admin(self):
        return self.role == self.ADMIN

    @property
    def is_technicien(self):
        return self.role == self.TECHNICIEN

    @property
    def is_client(self):
        return self.role == self.CLIENT


class TokenVerificationEmail(models.Model):
    """
    Token for email verification (signup) and password reset.
    UUID4 token, single-use, with configurable expiration.
    """
    TOKEN_TYPES = [
        ('email_verification', 'Vérification email'),
        ('password_reset', 'Réinitialisation mot de passe'),
    ]

    utilisateur = models.ForeignKey(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name='tokens_verification'
    )
    token = models.UUIDField(unique=True, editable=False)
    type_token = models.CharField(
        max_length=25,
        choices=TOKEN_TYPES
    )
    cree_le = models.DateTimeField(auto_now_add=True)
    expire_le = models.DateTimeField()
    utilise = models.BooleanField(default=False)

    class Meta:
        db_table = 'token_verification_email'
        verbose_name = 'Token de vérification'
        verbose_name_plural = 'Tokens de vérification'

    def __str__(self):
        return f"Token {self.type_token} pour {self.utilisateur.email}"

    @property
    def est_expire(self):
        """Check if the token has expired."""
        return timezone.now() > self.expire_le

    @property
    def est_valide(self):
        """Check if the token is valid (not expired and not used)."""
        return not self.est_expire and not self.utilise
