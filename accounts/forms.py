from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Электронная почта")

    class Meta:
        model = CustomUser
        fields = ("username", "email", "first_name", "last_name")


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ("username", "email", "first_name", "last_name")
        labels = {
            "username": "Логин",
            "email": "Электронная почта",
            "first_name": "Имя",
            "last_name": "Фамилия",
        }
