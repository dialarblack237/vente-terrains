from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.utils.text import slugify
from ckeditor.fields import RichTextField  # ➕ import CKEditor
from django.utils import timezone

# --- UTILISATEURS ET PROFILS ---

class Utilisateur(AbstractUser):
    ROLES = (
        ('client', 'Client'),
        ('admin', 'Admin'),
    )
    role = models.CharField(max_length=10, choices=ROLES, default='client')

class Profil(models.Model):
    utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE, related_name='profil')
    telephone = models.CharField(max_length=20, blank=True)
    photo = models.ImageField(upload_to='avatars/', blank=True, null=True)

# --- TERRAIN ET MÉTADONNÉES ---

class Terrain(models.Model):
    STATUS_CHOICES = [
        ('disponible', 'Disponible'),
        ('reserve', 'Réservé'),
        ('vendu', 'Vendu'),
    ]
    STATUT_JURIDIQUE_CHOICES = [
        ('titre foncier', 'Titre foncier'),
        ('en cours', 'En cours'),
    ]
    titre = models.CharField(max_length=200)
    description = RichTextField()  # ✅ Editeur riche
    localisation = models.CharField(max_length=255)
    superficie = models.DecimalField(max_digits=10, decimal_places=2)  # en m²
    prix = models.DecimalField(max_digits=12, decimal_places=2)
    statut = models.CharField(max_length=10, choices=STATUS_CHOICES, default='disponible')
    est_vedette = models.BooleanField(default=False)
    date_ajout = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    statut_juridique = models.CharField(max_length=20, choices=STATUT_JURIDIQUE_CHOICES, default='en cours')
    slug = models.SlugField(unique=True, blank=True)
    vendeur = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.titre)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.titre

class TerrainImage(models.Model):
    terrain = models.ForeignKey(Terrain, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='terrains/')
    description = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Image de {self.terrain.titre}"

# --- RESERVATIONS ET PAIEMENTS ---

class Reservation(models.Model):
    client = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    terrain = models.ForeignKey(Terrain, on_delete=models.CASCADE)
    date_reservation = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=20, choices=[
        ('en_attente','En attente'),
        ('confirmee','Confirmée'),
        ('annulee','Annulée')
    ], default='en_attente')

class Paiement(models.Model):
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE)
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    date_paiement = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=20, choices=[
        ('en_attente','En attente'),
        ('effectue','Effectué'),
        ('echec','Échec')
    ], default='en_attente')

# --- BLOG, ARTICLES, COMMENTAIRES ---

class Categorie(models.Model):
    nom = models.CharField(max_length=50)
    slug = models.SlugField(unique=True)

class Article(models.Model):
    titre = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    auteur = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True)
    contenu = RichTextField()
    categorie = models.ManyToManyField(Categorie, blank=True)

    date_creation = models.DateTimeField(auto_now_add=True)  # ✅ Date réelle de création
    date_publication = models.DateTimeField(null=True, blank=True)  # ✅ Mise à jour manuelle

    statut = models.CharField(
        max_length=10,
        choices=(
            ('brouillon', 'Brouillon'),
            ('publié', 'Publié')
        ),
        default='brouillon'
    )
    image = models.ImageField(upload_to='articles/', blank=True, null=True)
    vues = models.PositiveIntegerField(default=0)
    likes = models.PositiveIntegerField(default=0)

    seo_title = models.CharField(max_length=70, blank=True)
    seo_description = models.CharField(max_length=160, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.titre)

        # Si nouvel article publié ou passage de brouillon à publié
        if self.pk:
            previous = Article.objects.get(pk=self.pk)
            if previous.statut != 'publié' and self.statut == 'publié':
                self.date_publication = timezone.now()
        else:
            if self.statut == 'publié':
                self.date_publication = timezone.now()

        super().save(*args, **kwargs)

    def __str__(self):
        return self.titre

class Commentaire(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True)
    contenu = RichTextField()  # ✅ Si tu veux commentaires formatés
    date = models.DateTimeField(auto_now_add=True)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    etat = models.CharField(max_length=10, choices=(
        ('en_attente','En attente'),
        ('approuvé','Approuvé'),
        ('masqué','Masqué')
    ), default='en_attente')

# --- FONCTIONNALITÉS CLIENT ---

class Favorite(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    terrain = models.ForeignKey(Terrain, on_delete=models.CASCADE)
    date_ajout = models.DateTimeField(auto_now_add=True)

class Consultation(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    terrain = models.ForeignKey(Terrain, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)

# --- LOGS & NOTIFICATIONS ---

class AuditLog(models.Model):
    admin = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True)
    action = models.TextField()  # 👈 Généralement pas besoin de RichText ici
    date = models.DateTimeField(auto_now_add=True)

class Notification(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    message = RichTextField()  # ✅ Si notifications formatées (liens, couleurs, etc.)
    lu = models.BooleanField(default=False)
    date = models.DateTimeField(auto_now_add=True)


# models.py

class Equipe(models.Model):
    nom = models.CharField(max_length=100)
    poste = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='equipe/')
    bio = RichTextField()
    linkedin = models.URLField(blank=True, null=True)
    facebook = models.URLField(blank=True, null=True)

class Temoin(models.Model):
    prenom = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='temoignages/')
    avis = RichTextField()
    note = models.PositiveSmallIntegerField(default=5)  # entre 1 et 5 étoiles

class MessageContact(models.Model):
    nom = models.CharField(max_length=100)
    email = models.EmailField()
    telephone = models.CharField(max_length=20, blank=True)
    message = models.TextField()
    date_envoi = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message de {self.nom} ({self.email})"


class NewsletterAbonne(models.Model):
    email = models.EmailField(unique=True)
    date_abonnement = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email