from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate
from .models import User

class ClientRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone = forms.CharField(required=True, max_length=20, label="Numéro de téléphone")

    class Meta:
        model = User
        fields = ("username", "email", "phone", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.role = "client"
        user.phone = self.cleaned_data["phone"]
        if commit:
            user.save()
        return user

class LivreurRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone = forms.CharField(required=True, max_length=20, label="Numéro de téléphone")

    class Meta:
        model = User
        fields = ("username", "email", "phone", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.role = "livreur"
        user.phone = self.cleaned_data["phone"]
        if commit:
            user.save()
        return user

class ClientLoginForm(forms.Form):
    identifier = forms.CharField(label="Nom d'utilisateur, email ou téléphone", max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

    def clean(self):
        cleaned_data = super().clean()
        identifier = cleaned_data.get('identifier')
        password = cleaned_data.get('password')
        user = None
        if identifier and password:
            # Recherche par username, email ou phone
            try:
                user = User.objects.get(username=identifier)
            except User.DoesNotExist:
                try:
                    user = User.objects.get(email=identifier)
                except User.DoesNotExist:
                    try:
                        user = User.objects.get(phone=identifier)
                    except User.DoesNotExist:
                        pass
            if user:
                if not user.check_password(password):
                    raise forms.ValidationError("Mot de passe incorrect.")
                if not user.is_active:
                    raise forms.ValidationError("Ce compte est inactif.")
                cleaned_data['user'] = user
            else:
                raise forms.ValidationError("Aucun utilisateur trouvé avec cet identifiant.")
        return cleaned_data
