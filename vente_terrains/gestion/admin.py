from django.contrib import admin
from django.template.response import TemplateResponse
from django.db.models import Sum
from .models import (
    Utilisateur, Profil, Terrain, TerrainImage, Reservation, Paiement,
    Article, Categorie, Commentaire, Favorite, Consultation,
    AuditLog, Notification, Equipe, Temoin, MessageContact, NewsletterAbonne
)

class TerrainImageInline(admin.TabularInline):
    model = TerrainImage
    extra = 1

class TerrainAdmin(admin.ModelAdmin):
    inlines = [TerrainImageInline]
    list_display = ('titre', 'localisation', 'prix', 'statut')
    list_filter = ('statut', 'localisation')
    search_fields = ('titre', 'localisation')
    prepopulated_fields = {'slug': ('titre',)}

class ArticleAdmin(admin.ModelAdmin):
    list_display = ('titre', 'auteur', 'statut', 'date_publication')
    list_filter = ('statut', 'categorie', 'date_publication')
    search_fields = ('titre', 'contenu')
    prepopulated_fields = {'slug': ('titre',)}

class CategorieAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('nom',)}

class ProfilAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'telephone')

class ReservationAdmin(admin.ModelAdmin):
    list_display = ('client', 'terrain', 'date_reservation', 'statut')
    list_filter = ('statut',)

class PaiementAdmin(admin.ModelAdmin):
    list_display = ('reservation', 'montant', 'date_paiement', 'statut')
    list_filter = ('statut',)

class CommentaireAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'contenu', 'date', 'etat')
    list_filter = ('etat', 'date')

class ConsultationAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'terrain', 'date')
    date_hierarchy = 'date'

class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('admin', 'action', 'date')
    date_hierarchy = 'date'

class NotificationAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'message', 'date', 'lu')
    list_filter = ('lu', 'date')
    date_hierarchy = 'date'


class EquipeAdmin(admin.ModelAdmin):
    list_display = ('nom', 'poste', 'linkedin', 'facebook')
    search_fields = ('nom', 'poste')

class TemoinAdmin(admin.ModelAdmin):
    list_display = ('prenom', 'note')
    search_fields = ('prenom', 'avis')

class NewsletterAbonneAdmin(admin.ModelAdmin):
    list_display = ('email', 'date_abonnement')


admin.site.register(Utilisateur)
admin.site.register(Profil, ProfilAdmin)
admin.site.register(Terrain, TerrainAdmin)
admin.site.register(Reservation, ReservationAdmin)
admin.site.register(Paiement, PaiementAdmin)
admin.site.register(Article, ArticleAdmin)
admin.site.register(Categorie, CategorieAdmin)
admin.site.register(Commentaire, CommentaireAdmin)
admin.site.register(Favorite)
admin.site.register(Consultation, ConsultationAdmin)
admin.site.register(AuditLog, AuditLogAdmin)
admin.site.register(Notification, NotificationAdmin)
admin.site.register(Equipe, EquipeAdmin)
admin.site.register(Temoin, TemoinAdmin)
admin.site.register(MessageContact)
admin.site.register(NewsletterAbonne, NewsletterAbonneAdmin)


# Personnalisation de l'interface d'administration
admin.site.site_header = "Vente de Terrains - Administration"
admin.site.site_title = "Vente de Terrains"
admin.site.index_title = "Tableau de bord - Vente de Terrains"

# --- Surcharge de la page d'accueil admin pour ajouter stats ---
# Sauvegarde la vue index originale
# original_index = admin.site.index

# def custom_index(request, extra_context=None):
#     stats = {
#         'total_terrains': Terrain.objects.count(),
#         'terrains_disponibles': Terrain.objects.filter(statut='disponible').count(),
#         'terrains_vendus': Terrain.objects.filter(statut='vendu').count(),
#         'nombre_reservations': Reservation.objects.count(),
#         'paiements_effectues': Paiement.objects.filter(statut='effectue').count(),
#         'total_paiements': Paiement.objects.filter(statut='effectue').aggregate(total=Sum('montant'))['total'] or 0,
#         'nombre_clients': Utilisateur.objects.filter(role='client').count(),
#     }

#     if extra_context is None:
#         extra_context = {}
#     extra_context.update(stats)

#     return original_index(request, extra_context=extra_context)

# admin.site.index = custom_index
