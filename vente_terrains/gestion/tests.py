from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from gestion.models import Article, Terrain, Utilisateur


class PublicPagesTests(TestCase):
    """Public pages should load without being logged in."""

    def test_static_pages_return_200(self):
        for name in ('home', 'a_propos', 'contact', 'connexion',
                     'mentions_legales', 'politique_confidentialite',
                     'liste_terrains', 'liste_articles'):
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_client_area_requires_login(self):
        response = self.client.get(reverse('espace_client'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('login', response.url)


class TerrainTests(TestCase):
    def setUp(self):
        self.small = Terrain.objects.create(
            titre='Lot Bonamoussadi', description='Petit lot', localisation='Douala',
            superficie=Decimal('300'), prix=Decimal('5000000'), statut='disponible',
            statut_juridique='titre foncier', est_vedette=True,
        )
        self.big = Terrain.objects.create(
            titre='Grand terrain Mfou', description='Grand lot', localisation='Yaoundé',
            superficie=Decimal('1500'), prix=Decimal('20000000'), statut='vendu',
        )

    def test_slug_is_generated_from_title(self):
        self.assertEqual(self.small.slug, 'lot-bonamoussadi')

    def test_detail_page(self):
        response = self.client.get(reverse('detail_terrain', args=[self.small.slug]))
        self.assertEqual(response.status_code, 200)

    def test_unknown_terrain_is_404(self):
        self.assertEqual(self.client.get(reverse('detail_terrain', args=['nope'])).status_code, 404)

    def test_filter_by_location(self):
        response = self.client.get(reverse('liste_terrains'), {'localisation': 'Douala'})
        self.assertEqual(list(response.context['terrains']), [self.small])

    def test_filter_by_area_and_price(self):
        response = self.client.get(reverse('liste_terrains'), {'superficie': '1000+'})
        self.assertEqual(list(response.context['terrains']), [self.big])
        response = self.client.get(reverse('liste_terrains'), {'prix': '6000000'})
        self.assertEqual(list(response.context['terrains']), [self.small])

    def test_filter_by_availability_and_legal_status(self):
        response = self.client.get(reverse('liste_terrains'), {'disponibilite': 'vendu'})
        self.assertEqual(list(response.context['terrains']), [self.big])
        response = self.client.get(reverse('liste_terrains'), {'statut_juridique': 'titre foncier'})
        self.assertEqual(list(response.context['terrains']), [self.small])

    def test_invalid_price_is_ignored(self):
        response = self.client.get(reverse('liste_terrains'), {'prix': 'abc'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['terrains'].count(), 2)

    def test_sort_by_price(self):
        response = self.client.get(reverse('liste_terrains'), {'tri': 'prix_desc'})
        self.assertEqual(list(response.context['terrains']), [self.big, self.small])


class ArticleTests(TestCase):
    def setUp(self):
        self.author = Utilisateur.objects.create_user('auteur', 'a@example.com', 'pass12345!')

    def test_publication_date_set_when_published(self):
        draft = Article.objects.create(titre='Brouillon', contenu='x', auteur=self.author)
        self.assertIsNone(draft.date_publication)
        draft.statut = 'publié'
        draft.save()
        self.assertIsNotNone(draft.date_publication)

    def test_drafts_are_hidden_from_public(self):
        Article.objects.create(titre='Caché', contenu='x', auteur=self.author)
        published = Article.objects.create(titre='Visible', contenu='y', auteur=self.author, statut='publié')
        self.assertEqual(self.client.get(reverse('detail_article', args=['cache'])).status_code, 404)
        self.assertEqual(self.client.get(reverse('detail_article', args=[published.slug])).status_code, 200)
        listing = self.client.get(reverse('liste_articles'))
        self.assertEqual([a.titre for a in listing.context['page_obj']], ['Visible'])

    def test_view_counter_increments(self):
        article = Article.objects.create(titre='Compteur', contenu='y', auteur=self.author, statut='publié')
        self.client.get(reverse('detail_article', args=[article.slug]))
        article.refresh_from_db()
        self.assertEqual(article.vues, 1)

    def test_like_requires_post(self):
        article = Article.objects.create(titre='Like', contenu='y', auteur=self.author, statut='publié')
        self.assertEqual(self.client.get(reverse('like_article', args=[article.slug])).status_code, 405)
        self.client.post(reverse('like_article', args=[article.slug]))
        article.refresh_from_db()
        self.assertEqual(article.likes, 1)


class UserTests(TestCase):
    def test_custom_user_has_default_client_role(self):
        user = Utilisateur.objects.create_user('bob', 'bob@example.com', 'pass12345!')
        self.assertEqual(user.role, 'client')
