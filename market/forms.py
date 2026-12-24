from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Item, ExchangeRequest


class ItemForm(forms.ModelForm):
    """
    Форма для добавления и редактирования вещи на барахолке.
    """
    class Meta:
        model = Item
        fields = [
            'title',
            'description',
            'category',
            'tags',
            'exchange_wishlist',
            'allow_money',
            'price',
            'image_url',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например: Винтажная куртка',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Опишите состояние и особенности вещи',
            }),
            'category': forms.Select(attrs={
                'class': 'form-control',
            }),
            'tags': forms.CheckboxSelectMultiple(),
            'exchange_wishlist': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например: органайзер, книги или настольная игра',
            }),
            'allow_money': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Укажите сумму в рублях (или оставьте пустым)',
                'min': 0,
            }),
            'image_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://...',
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        if not cleaned_data.get('allow_money'):
            cleaned_data['price'] = None
        return cleaned_data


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
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Имя пользователя'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Пароль'})
    )


class ExchangeRequestForm(forms.ModelForm):
    """
    Форма для предложения обмена своей вещи на чужую.
    """
    class Meta:
        model = ExchangeRequest
        fields = ['offered_item', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Напишите сообщение владельцу (например: "Обменяю с доплатой или без")',
            }),
        }