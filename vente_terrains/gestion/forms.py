from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Utilisateur
from .models import Profil, Commentaire
from django.contrib.auth.models import User
from .models import NewsletterAbonne

class ConnexionForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'input'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'input'}))

class InscriptionForm(UserCreationForm):
    class Meta:
        model = Utilisateur
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'input'}),
            'first_name': forms.TextInput(attrs={'class': 'input'}),
            'last_name': forms.TextInput(attrs={'class': 'input'}),
            'email': forms.EmailInput(attrs={'class': 'input'}),
        }

class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

class ProfilForm(forms.ModelForm):
    class Meta:
        model = Profil
        fields = ['telephone', 'photo']
        widgets = {
            'photo': forms.ClearableFileInput(attrs={'class': 'block w-full text-sm text-gray-500'}),
        }


class CommentaireForm(forms.ModelForm):
    class Meta:
        model = Commentaire
        fields = ['contenu']
        widgets = {
            'contenu': forms.Textarea(attrs={
                'class': 'w-full border border-gray-300 p-3 rounded focus:outline-none focus:ring-2 focus:ring-green-500',
                'rows': 4,
                'placeholder': 'Écrivez votre commentaire ici...',
            }),
        }


class NewsletterForm(forms.ModelForm):
    class Meta:
        model = NewsletterAbonne
        fields = ['email']
        widgets = {
            'email': forms.EmailInput(attrs={
                'placeholder': 'Votre email',
                'class': 'w-full border px-3 py-2 rounded mb-4'
            })
        }