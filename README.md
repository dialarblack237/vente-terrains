# 🏞️ Vente Terrains

[![CI](https://github.com/dialablack237/vente-terrains/actions/workflows/ci.yml/badge.svg)](https://github.com/dialablack237/vente-terrains/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12%20|%203.13-blue)
![Django](https://img.shields.io/badge/django-5.2-092E20)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A Django web application for **selling land plots** (*terrains*) in Cameroon. Visitors can browse and filter
available plots, read the agency's blog, contact the team and create a client account. Staff manage everything
(plots, photos, articles, comments, reservations, messages…) from a customised admin dashboard.

> The user interface is in **French**; the code identifiers (models, URLs, templates) are French too.
> A short glossary is provided [below](#glossary).

---

## ✨ Features

**Public site**
- Home page with featured plots, latest articles and a "why choose us" section
- Plot catalogue with filters (location, area range, max price, legal status, availability) and sorting
- Plot detail page with photo gallery
- Blog with search, categories, pagination, view counter, likes and moderated comments
- About page (company presentation, team, customer testimonials)
- Contact form (saved in the database + email notification)
- Newsletter subscription
- Legal pages: *Mentions légales* and *Politique de confidentialité*

**Client area**
- Sign up / log in with email
- Personal space: profile photo and phone, reservations, favourites, comments
- Plot requests (reservations) and favourites

**Administration**
- Admin theme powered by Jazzmin, with rich-text editing (CKEditor) for descriptions and articles
- Inline photo upload on each plot, automatic slugs, filters and search on every model
- Audit log and notifications models

---

## 🧰 Tech stack

| Layer | Technology |
|-------|------------|
| Backend | Python, **Django 5.2** |
| Database | **PostgreSQL** (SQLite supported for quick local runs) |
| Auth | Custom user model (`Utilisateur`) + `django-allauth` (email login) |
| Admin | `django-jazzmin`, `django-admin-interface`, `django-colorfield` |
| Rich text | `django-ckeditor` |
| Forms | `django-widget-tweaks` |
| Front-end | Django templates, **Tailwind CSS** (CDN), Font Awesome, Leaflet, Poppins font |
| Images | Pillow |

---

## 🚀 Getting started

### Prerequisites
- Python 3.12 or 3.13
- Git
- PostgreSQL (optional – you can use SQLite to try the project)

### 1. Clone the repository
```bash
git clone https://github.com/dialablack237/vente-terrains.git
cd vente-terrains
```

### 2. Create a virtual environment and install dependencies
```bash
# Windows (PowerShell)
python -m venv env
env\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv env
source env/bin/activate

pip install -r requirements.txt
```

### 3. Configure your environment
```bash
cp .env.example .env        # Windows: copy .env.example .env
```
Open `.env` and set at least `DJANGO_SECRET_KEY` and your database password.
To try the project **without PostgreSQL**, just set `DB_ENGINE=sqlite`.

Generate a secret key with:
```bash
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
```

### 4. Create the database (PostgreSQL only)
```sql
CREATE DATABASE venteterrains;
```

### 5. Migrate, create an admin and run
```bash
cd vente_terrains
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

| URL | What |
|-----|------|
| http://127.0.0.1:8000/ | Public website |
| http://127.0.0.1:8000/admin/ | Admin dashboard |

> 💡 In the admin, add a few **Terrains** (tick *Est vedette* to feature them on the home page),
> some **Catégories** and **Articles** (set status to *Publié*) to see the site come alive.

---

## ⚙️ Configuration

All settings come from environment variables (loaded from `.env`):

| Variable | Default | Description |
|----------|---------|-------------|
| `DJANGO_SECRET_KEY` | insecure dev key | Django secret key – **always set your own** |
| `DJANGO_DEBUG` | `True` | Set to `False` in production |
| `DJANGO_ALLOWED_HOSTS` | *(empty)* | Comma-separated hostnames (required if debug is off) |
| `DB_ENGINE` | `postgresql` | `postgresql` or `sqlite` |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` | `venteterrains` / `postgres` / *(empty)* / `localhost` / `5432` | PostgreSQL connection |
| `EMAIL_BACKEND` | console | Prints emails in the terminal during development |
| `DEFAULT_FROM_EMAIL`, `CONTACT_EMAIL` | placeholders | Sender and recipient of contact-form emails |

---

## 🧪 Running the tests

```bash
cd vente_terrains
DB_ENGINE=sqlite python manage.py test        # Windows PowerShell: $env:DB_ENGINE="sqlite"; python manage.py test
```
Tests also run automatically on every push through GitHub Actions (`.github/workflows/ci.yml`).

---

## 🗂️ Project structure

```
vente-terrains/
├── .github/workflows/ci.yml     # Continuous integration
├── .env.example                 # Template for your local .env
├── requirements.txt             # Pinned dependencies
├── README.md  LICENSE  CONTRIBUTING.md  SECURITY.md
└── vente_terrains/              # Django project root (contains manage.py)
    ├── manage.py
    ├── vente_terrains/          # Project config: settings, urls, wsgi/asgi
    ├── gestion/                 # Main app
    │   ├── models.py            # Data model
    │   ├── views.py             # Page logic
    │   ├── forms.py  admin.py  urls.py  tests.py
    │   ├── migrations/
    │   ├── static/images/       # Default images
    │   └── templates/           # Pages + components/ (header, footer, sections)
    └── media/                   # User uploads (ignored by Git)
```

---

## 🗄️ Data model

```mermaid
erDiagram
    Utilisateur ||--o| Profil : has
    Utilisateur ||--o{ Terrain : "sells (vendeur)"
    Utilisateur ||--o{ Reservation : makes
    Utilisateur ||--o{ Favorite : saves
    Utilisateur ||--o{ Consultation : views
    Utilisateur ||--o{ Article : writes
    Utilisateur ||--o{ Commentaire : posts
    Utilisateur ||--o{ Notification : receives
    Utilisateur ||--o{ AuditLog : triggers
    Terrain ||--o{ TerrainImage : has
    Terrain ||--o{ Reservation : "is requested in"
    Terrain ||--o{ Favorite : "is saved in"
    Reservation ||--o{ Paiement : has
    Article }o--o{ Categorie : "belongs to"
    Article ||--o{ Commentaire : "receives (generic FK)"
```

Standalone models: `Equipe` (team members), `Temoin` (testimonials), `MessageContact` (contact messages),
`NewsletterAbonne` (newsletter subscribers).

---

## 🌐 Main routes

| Route | Name | Description |
|-------|------|-------------|
| `/` | `home` | Home page |
| `/terrains/` · `/terrains/<slug>/` | `liste_terrains` · `detail_terrain` | Catalogue and detail |
| `/articles/` · `/articles/<slug>/` | `liste_articles` · `detail_article` | Blog |
| `/a-propos/` · `/contact/` | `a_propos` · `contact` | Company pages |
| `/connexion/` | `connexion` | Combined login / sign-up |
| `/mon-compte/` · `/modifier/profil/` | `espace_client` · `modifier_profil` | Client area |
| `/faire-demande/<slug>/` | `faire_demande` | Request a plot |
| `/favoris/ajouter/<slug>/` | `ajouter_favori` | Add to favourites |
| `/admin/` | – | Administration |

---

## ⚠️ Known issues / roadmap

This project is a work in progress. Known items to address:

- [ ] **Notifications crash** – several views (`connexion_inscription`, `faire_demande`, `ajouter_favori`,
      `modifier_profil`, `detail_article` comment form, `contact` when logged in) call
      `Notification.objects.create(destinataire=..., type=...)`, but the `Notification` model only defines
      `utilisateur`, `message` and `lu`. Either rename the arguments in the views or add the missing
      `type` field to the model (and use `utilisateur`).
- [ ] The newsletter view creates a `Notification` with `utilisateur=None` for anonymous visitors, which the
      model does not allow.
- [ ] `UserForm` imports `django.contrib.auth.models.User`; it should use `get_user_model()` (the project
      uses the custom `Utilisateur` model).
- [ ] Some images referenced by templates are not in `static/images/` (`hero-terrain.jpg`, `no-image.jpg`,
      `logo.png`, `default_user.png`). Add them or point templates to existing files.
- [ ] Footer social links and WhatsApp number are placeholders (`votresite`, `2376XXXXXXX`).
- [ ] `django-ckeditor` (CKEditor 4) is no longer maintained; consider `django-ckeditor-5`.
- [ ] Deprecated `django-allauth` settings (`ACCOUNT_AUTHENTICATION_METHOD`, `ACCOUNT_EMAIL_REQUIRED`,
      `ACCOUNT_USERNAME_REQUIRED`) – migrate to `ACCOUNT_LOGIN_METHODS` / `ACCOUNT_SIGNUP_FIELDS`.
- [ ] Both Jazzmin and `admin_interface` are enabled; pick one admin theme.
- [ ] Online payments (`Paiement`) exist only as a model – no payment flow yet.
- [ ] Extend test coverage to authenticated flows once the issues above are fixed.

---

## 📖 Glossary

| French | English |
|--------|---------|
| Terrain | Land plot |
| Vente | Sale |
| Superficie | Area (m²) |
| Titre foncier | Land title (legal ownership deed) |
| Vedette | Featured |
| Utilisateur / Profil | User / Profile |
| Équipe / Témoin | Team / Testimonial |
| Mentions légales / Politique de confidentialité | Legal notice / Privacy policy |

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Security issues: see [SECURITY.md](SECURITY.md).

## 📄 License

Released under the [MIT License](LICENSE).

## 👤 Author

**dialablack237** – [github.com/dialablack237](https://github.com/dialablack237)
