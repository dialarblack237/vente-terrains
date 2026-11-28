from django.urls import path
from . import views
from .views import LogoutView

from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name='home'),
    path('a-propos/', views.a_propos, name='a_propos'),
    path("contact/", views.contact, name="contact"),
    path('connexion/', views.connexion_inscription, name='connexion'),
    path('deconnexion/', auth_views.LogoutView.as_view(next_page='connexion'), name='deconnexion'),
    path('mon-compte/', views.espace_client, name='espace_client'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('modifier/profil/', views.modifier_profil, name='modifier_profil'),
    path('mentions-legales/', views.mentions_legales, name='mentions_legales'),
    path('politique-confidentialite/', views.politique_confidentialite, name='politique_confidentialite'),
    path('faire-demande/<slug:slug>/', views.faire_demande, name='faire_demande'),
    path('favoris/ajouter/<slug:slug>/', views.ajouter_favori, name='ajouter_favori'),
    path('terrains/', views.liste_terrains, name='liste_terrains'),
    path('terrains/<slug:slug>/', views.detail_terrain, name='detail_terrain'),
    path('articles/', views.liste_articles, name='liste_articles'),
    path('articles/<slug:slug>/', views.detail_article, name='detail_article'),
    path('articles/<slug:slug>/like/', views.like_article, name='like_article'),
    path('abonnement/', views.accueil, name='accueil'),

]
