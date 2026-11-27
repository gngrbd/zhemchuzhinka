from django import forms
from .models import Item

from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User

from .models import Item, ExchangeRequest


class RegisterForm(UserCreationForm):
    """
    Форма регистрации нового пользователя.
    """
    email = forms.EmailField(required=True, help_text='Обязательное поле')

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class LoginForm(AuthenticationForm):
    """
    Форма входа для существующего пользователя.
    """
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Имя пользователя'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Пароль'}))

class ItemForm(forms.ModelForm):
    """
    Форма для добавления новой вещи на барахолку.
    Наследуется от ModelForm, чтобы автоматически связать поля с моделью Item.
    """
    class Meta:
        model = Item
        # Указываем, какие поля должны быть в форме
        fields = ['title', 'description', 'category', 'tags', 'image_url']
        
        # Добавляем классы и подсказки для красивого отображения (можно стилизовать через CSS)
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: Винтажная куртка'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Опишите состояние и особенности вещи'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'tags': forms.CheckboxSelectMultiple(), # Теги как чекбоксы
            'image_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://...'}),
        }

class RegisterForm(UserCreationForm):
    """
    Форма регистрации нового пользователя.
    """
    email = forms.EmailField(required=True, help_text='Обязательное поле')

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class LoginForm(AuthenticationForm):
    """
    Форма входа для существующего пользователя.
    """
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Имя пользователя'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Пароль'}))


class ExchangeRequestForm(forms.ModelForm):
    """
    Форма для предложения обмена своей вещи на чужую.
    """
    class Meta:
        model = ExchangeRequest
        # Пользователь выбирает только свою вещь и пишет комментарий.
        # wanted_item и from_user мы заполним автоматически во views.py
        fields = ['offered_item', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3, 
                'placeholder': 'Напишите сообщение владельцу (например: "Обменяю с доплатой или без")'
            }),
        }