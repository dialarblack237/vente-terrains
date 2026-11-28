from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from django.contrib.auth import logout
from gestion.models import Terrain, Article, Categorie, NewsletterAbonne, Equipe, Temoin, MessageContact, Profil, Reservation, Favorite, Commentaire
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.conf import settings
from .forms import ConnexionForm, InscriptionForm, UserForm, ProfilForm, CommentaireForm, NewsletterForm
from django.db.models import Q
from django.views import View
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.contrib.contenttypes.models import ContentType
from django.utils.html import strip_tags
from django.utils.safestring import mark_safe

def home(request):
    terrains_vedette = Terrain.objects.filter(est_vedette=True)[:6]
    articles = Article.objects.order_by('-date_publication')[:3]
    return render(request, 'home.html', {
        'terrains_vedette': terrains_vedette,
        'articles': articles,
        'hero_image_url': '/static/images/hero-terrain.jpg',
    })


def liste_terrains(request):
    terrains = Terrain.objects.all()

    # Récupération des filtres GET
    localisation = request.GET.get('localisation', '')
    superficie = request.GET.get('superficie', '')
    prix_max = request.GET.get('prix', '')
    statut_juridique = request.GET.getlist('statut_juridique')
    disponibilite = request.GET.getlist('disponibilite')
    tri = request.GET.get('tri', '')

    # Filtres dynamiques
    if localisation:
        terrains = terrains.filter(localisation__icontains=localisation)

    if superficie:
        if superficie == "0-500":
            terrains = terrains.filter(superficie__lt=500)
        elif superficie == "500-1000":
            terrains = terrains.filter(superficie__gte=500, superficie__lte=1000)
        elif superficie == "1000+":
            terrains = terrains.filter(superficie__gt=1000)

    if prix_max:
        try:
            terrains = terrains.filter(prix__lte=int(prix_max))
        except ValueError:
            pass  # Ignore un prix non convertible

    if statut_juridique:
        terrains = terrains.filter(statut_juridique__in=statut_juridique)

    if disponibilite:
        terrains = terrains.filter(statut__in=disponibilite)

    # Tri
    if tri == 'prix_asc':
        terrains = terrains.order_by('prix')
    elif tri == 'prix_desc':
        terrains = terrains.order_by('-prix')
    elif tri == 'nouveaux':
        terrains = terrains.order_by('-date_ajout')
    elif tri == 'superficie_desc':
        terrains = terrains.order_by('-superficie')

    # Contexte passé au template
    context = {
        'terrains': terrains,
        'localisation': localisation,
        'superficie_selectionnee': superficie,
        'prix_max': prix_max,
        'statuts_juridiques_selectionnes': statut_juridique,
        'disponibilites_selectionnees': disponibilite,
        'tri_selectionne': tri,
    }

    return render(request, 'liste_terrains.html', context)


def detail_terrain(request, slug):
    terrain = get_object_or_404(Terrain, slug=slug,)
    return render(request, 'terrain_detail.html', {
        'terrain': terrain
    })

def liste_articles(request):
    search_query = request.GET.get('q', '')
    categorie_id = request.GET.get('categorie', '')

    # Ne récupérer que les articles publiés
    articles = Article.objects.filter(statut='publié')

    if search_query:
        articles = articles.filter(
            Q(titre__icontains=search_query) |
            Q(contenu__icontains=search_query)
        )

    if categorie_id:
        articles = articles.filter(categorie__id=categorie_id)

    categories = Categorie.objects.all()

    # Pagination
    paginator = Paginator(articles.order_by('-date_publication'), 6)  # 6 par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Ajouter un champ tronqué et safe à chaque article
    for article in page_obj:
        plain_text = strip_tags(article.contenu)
        truncated = ' '.join(plain_text.split()[:25]) + '...'
        article.truncated_contenu = mark_safe(truncated)

    return render(request, 'liste_articles.html', {
        'page_obj': page_obj,
        'categories': categories,
        'search_query': search_query,
        'selected_categorie': categorie_id
    })



from gestion.models import AuditLog, Notification  # à ajouter en haut si pas déjà importé

def detail_article(request, slug):
    article = get_object_or_404(Article, slug=slug, statut='publié')

    # Incrémenter les vues
    article.vues += 1
    article.save()

    # Articles similaires et commentaires
    categories = article.categorie.all()
    articles_similaires = Article.objects.filter(
        categorie__in=categories,
        statut='publié'
    ).exclude(id=article.id).distinct()[:4]

    content_type = ContentType.objects.get_for_model(Article)
    commentaires = Commentaire.objects.filter(
        content_type=content_type,
        object_id=article.id,
        etat='approuvé'
    ).order_by('-date')[:3]

    commentaire_form = None
    if request.user.is_authenticated:
        if request.method == 'POST':
            commentaire_form = CommentaireForm(request.POST)
            if commentaire_form.is_valid():
                nouveau_commentaire = commentaire_form.save(commit=False)
                nouveau_commentaire.utilisateur = request.user
                nouveau_commentaire.content_type = content_type
                nouveau_commentaire.object_id = article.id
                nouveau_commentaire.etat = 'en_attente'  # ou 'approuvé'
                nouveau_commentaire.save()

                # 🔐 Log de l'action
                AuditLog.objects.create(
                    admin=request.user,
                    action=f"A ajouté un commentaire sur l'article : {article.titre}"
                )

                # 🔔 Notification
                Notification.objects.create(
                    destinataire=request.user,
                    message=f"Votre commentaire sur « {article.titre} » a été enregistré et est en attente de validation.",
                    type="commentaire"
                )

                return redirect('detail_article', slug=slug)
        else:
            commentaire_form = CommentaireForm()

    return render(request, 'detail_article.html', {
        'article': article,
        'articles_similaires': articles_similaires,
        'commentaires': commentaires,
        'commentaire_form': commentaire_form
    })

def a_propos(request):
    # Données statiques pour la section présentation entreprise
    presentation = {
        'annee_creation': 2013,
        'mission': "Faciliter l’accès à la propriété foncière fiable et transparente",
        'valeurs': ["Transparence", "Expertise", "Proximité"],
        'zones_activite': ["Douala", "Yaoundé", "Bafoussam"],
        'stats': {
            'terrains_vendus': 25,
            'annees_experience': 2,
            'clients_satisfaits': 25,
        },
        'vision': ("Nous croyons que tout le monde mérite un accès sécurisé à la terre. "
                   "Nous nous engageons à vérifier chaque terrain pour garantir sa conformité juridique."),
    }

    # Récupérer l'équipe depuis la base
    equipe = Equipe.objects.all()

    # Récupérer les témoignages clients
    temoins = Temoin.objects.all()

    return render(request, "a_propos.html", {
        'presentation': presentation,
        'equipe': equipe,
        'temoins': temoins,
    })


def contact(request):
    success = False
    if request.method == "POST":
        nom = request.POST.get('nom')
        email = request.POST.get('email')
        telephone = request.POST.get('telephone')
        message = request.POST.get('message')

        # Enregistrer en base de données
        contact_msg = MessageContact.objects.create(
            nom=nom,
            email=email,
            telephone=telephone,
            message=message
        )

        # Log de l'action
        if request.user.is_authenticated:
            AuditLog.objects.create(
                admin=request.user,
                action=f"A envoyé un message de contact : {message[:50]}"
            )
            Notification.objects.create(
                destinataire=request.user,
                message="Votre message de contact a bien été reçu.",
                type="contact"
            )

        # Envoi email (optionnel)
        contenu = f"Nom: {nom}\nEmail: {email}\nTéléphone: {telephone}\n\nMessage:\n{message}"
        send_mail(
            subject="Nouveau message via le formulaire de contact",
            message=contenu,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.CONTACT_EMAIL],
        )

        success = True

    return render(request, "contact.html", {'success': success})

from django.contrib import messages
from django.contrib.auth import login, authenticate, get_backends

def connexion_inscription(request):
    connexion_form = ConnexionForm()
    inscription_form = InscriptionForm()

    if request.method == 'POST':
        if 'login_submit' in request.POST:
            connexion_form = ConnexionForm(request.POST)
            if connexion_form.is_valid():
                email = connexion_form.cleaned_data['email']
                password = connexion_form.cleaned_data['password']
                user = authenticate(request, username=email, password=password)
                if user:
                    login(request, user)
                    messages.success(request, "Connexion réussie. Bienvenue !")
                    return redirect('espace_client')
                else:
                    messages.error(request, "Email ou mot de passe incorrect.")
            else:
                for field, errors in connexion_form.errors.items():
                    for error in errors:
                        label = connexion_form.fields.get(field, field).label
                        messages.error(request, f"{label} : {error}")

        elif 'register_submit' in request.POST:
            inscription_form = InscriptionForm(request.POST)
            if inscription_form.is_valid():
                user = inscription_form.save()

                # Créer automatiquement un profil vide pour ce nouvel utilisateur
                Profil.objects.create(utilisateur=user)

                # 🔐 Log & Notification
                AuditLog.objects.create(
                    admin=user,
                    action="Nouvelle inscription utilisateur"
                )
                Notification.objects.create(
                    destinataire=user,
                    message="Bienvenue ! Votre inscription a bien été prise en compte.",
                    type="inscription"
                )

                # Gestion manuelle du backend
                backend = get_backends()[0]
                user.backend = f"{backend.__module__}.{backend.__class__.__name__}"

                login(request, user)
                messages.success(request, "Inscription réussie. Vous êtes maintenant connecté.")
                return redirect('espace_client')
            else:
                for field, errors in inscription_form.errors.items():
                    for error in errors:
                        label = inscription_form.fields.get(field, field).label
                        messages.error(request, f"{label} : {error}")

    return render(request, 'connexion.html', {
        'connexion_form': connexion_form,
        'inscription_form': inscription_form
    })


@login_required
def espace_client(request):
    utilisateur = request.user
    profil = Profil.objects.get(utilisateur=utilisateur)
    reservations = Reservation.objects.filter(client=utilisateur)
    favoris = Favorite.objects.filter(utilisateur=utilisateur)
    commentaires = Commentaire.objects.filter(utilisateur=utilisateur)

    return render(request, 'espace_client.html', {
        'profil': profil,
        'reservations': reservations,
        'favoris': favoris,
        'commentaires': commentaires,
    })

class LogoutView(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            AuditLog.objects.create(
                admin=request.user,
                action="Déconnexion"
            )
        logout(request)
        return redirect('connexion')



from gestion.models import AuditLog, Notification

@login_required
def modifier_profil(request):
    user = request.user
    profil = user.profil  # si OneToOne relation profil.user

    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=user)
        profil_form = ProfilForm(request.POST, request.FILES, instance=profil)
        if user_form.is_valid() and profil_form.is_valid():
            user_form.save()
            profil_form.save()

            # 🔐 Log & Notification
            AuditLog.objects.create(
                admin=user,
                action="Mise à jour du profil utilisateur"
            )
            Notification.objects.create(
                destinataire=user,
                message="Votre profil a été mis à jour avec succès.",
                type="modification"
            )

            messages.success(request, "Profil mis à jour avec succès.")
            return redirect('espace_client')
        else:
            messages.error(request, "Merci de corriger les erreurs ci-dessous.")
    else:
        user_form = UserForm(instance=user)
        profil_form = ProfilForm(instance=profil)

    return render(request, 'modifier_profil.html', {
        'user_form': user_form,
        'profil_form': profil_form,
        'active_section': 'profil',
    })


def mentions_legales(request):
    return render(request, 'mentions_legales.html')


def politique_confidentialite(request):
    return render(request, 'politique_confidentialite.html')


@login_required(login_url='connexion')
def faire_demande(request, slug):
    terrain = get_object_or_404(Terrain, slug=slug)
    user = request.user

    # Vérifier si une réservation existe déjà
    existing = Reservation.objects.filter(client=user, terrain=terrain, statut='en_attente').exists()
    if existing:
        messages.info(request, "Vous avez déjà une demande en attente pour ce terrain.")
        return redirect('detail_terrain', slug=slug)

    # Créer la réservation
    Reservation.objects.create(client=user, terrain=terrain)

    # 🔐 Log & Notification
    AuditLog.objects.create(
        admin=user,
        action=f"Nouvelle demande de terrain pour « {terrain.titre} »"
    )
    Notification.objects.create(
        destinataire=user,
        message=f"Demande de terrain « {terrain.titre} » enregistrée. Vous serez contacté prochainement.",
        type="reservation"
    )

    messages.success(request, "Votre demande a bien été prise en compte. Nous vous contacterons bientôt.")
    return redirect('detail_terrain', slug=slug)


@login_required
def ajouter_favori(request, slug):
    terrain = get_object_or_404(Terrain, slug=slug)
    utilisateur = request.user

    exists = Favorite.objects.filter(utilisateur=utilisateur, terrain=terrain).exists()
    if exists:
        messages.info(request, "Ce terrain est déjà dans vos favoris.")
    else:
        Favorite.objects.create(utilisateur=utilisateur, terrain=terrain)

        # 🔐 Log & Notification
        AuditLog.objects.create(
            admin=utilisateur,
            action=f"Ajout du terrain « {terrain.titre} » aux favoris"
        )
        Notification.objects.create(
            destinataire=utilisateur,
            message=f"Le terrain « {terrain.titre} » a été ajouté à vos favoris.",
            type="favori"
        )

        messages.success(request, "Terrain ajouté à vos favoris.")

    return redirect('detail_terrain', slug=slug)


@require_POST
def like_article(request, slug):
    article = get_object_or_404(Article, slug=slug)
    article.likes += 1
    article.save()
    return redirect('detail_article', slug=slug)

def accueil(request):
    form_newsletter = NewsletterForm()

    if request.method == 'POST' and 'email' in request.POST:
        form_newsletter = NewsletterForm(request.POST)
        if form_newsletter.is_valid():
            email = form_newsletter.cleaned_data['email']

            if not NewsletterAbonne.objects.filter(email=email).exists():
                abonne = form_newsletter.save()

                # 🔔 Créer une notification
                Notification.objects.create(
                    utilisateur=request.user if request.user.is_authenticated else None,
                    message=f"Nouvel abonné à la newsletter : {email}"
                )

                # 🧾 Ajouter un log d’audit
                AuditLog.objects.create(
                    admin=request.user if request.user.is_authenticated else None,
                    action=f"Inscription à la newsletter avec l’email : {email}"
                )

                messages.success(request, "Merci pour votre abonnement à la newsletter.")
            else:
                messages.info(request, "Vous êtes déjà abonné à la newsletter.")
            return redirect(request.path)
        else:
            messages.error(request, "Email invalide.")

    return render(request, 'home.html', {
        'form_newsletter': form_newsletter,
    })