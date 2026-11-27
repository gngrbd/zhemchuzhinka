from django.test import TestCase
from django.contrib.auth.models import User
from .models import Category, Tag, Item


class CategoryModelTest(TestCase):
    """Тесты для модели Category."""
    
    def test_create_category(self):
        """Проверяем, что категория создаётся."""
        category = Category.objects.create(name='Тестовая категория')
        self.assertEqual(category.name, 'Тестовая категория')
        self.assertEqual(str(category), 'Тестовая категория')
    
    def test_category_str(self):
        """Проверяем строковое представление."""
        category = Category(name='Одежда')
        self.assertEqual(str(category), 'Одежда')


class TagModelTest(TestCase):
    """Тесты для модели Tag."""
    
    def test_create_tag(self):
        """Проверяем, что тег создаётся."""
        tag = Tag.objects.create(name='винтаж')
        self.assertEqual(tag.name, 'винтаж')
        self.assertEqual(str(tag), 'винтаж')


class ItemModelTest(TestCase):
    """Тесты для модели Item."""
    
    def setUp(self):
        """Создаём тестовые данные перед каждым тестом."""
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.category = Category.objects.create(name='Электроника')
        self.tag = Tag.objects.create(name='тест')
    
    def test_create_item(self):
        """Проверяем создание вещи."""
        item = Item.objects.create(
            title='Тестовая вещь',
            description='Описание тестовой вещи',
            category=self.category,
            owner=self.user,
            status='available'
        )
        self.assertEqual(item.title, 'Тестовая вещь')
        self.assertEqual(item.owner, self.user)
        self.assertEqual(item.status, 'available')
    
    def test_item_str(self):
        """Проверяем строковое представление."""
        item = Item(title='Мой тест', owner=self.user)
        self.assertEqual(str(item), 'Мой тест')
    
    def test_item_tags(self):
        """Проверяем связь многие-ко-многим с тегами."""
        item = Item.objects.create(
            title='Вещь с тегами',
            description='Описание',
            category=self.category,
            owner=self.user
        )
        item.tags.add(self.tag)
        self.assertIn(self.tag, item.tags.all())
    
    def test_item_status_choices(self):
        """Проверяем, что статус может быть только из списка."""
        item = Item(
            title='Тест',
            description='Тестовое описание',  # ← добавили это!
            owner=self.user,
            category=self.category,
            status='available'
        )
        # Это должно работать без ошибок
        item.full_clean()

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Category, Item


class HomeViewTest(TestCase):
    """Тесты для главной страницы."""
    
    def setUp(self):
        """Создаём тестовые данные."""
        self.client = Client()
        self.category = Category.objects.create(name='Тест')
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.item = Item.objects.create(
            title='Тестовая вещь',
            description='Описание',
            category=self.category,
            owner=self.user,
            status='available'
        )
    
    def test_home_page_status_code(self):
        """Проверяем, что главная страница открывается (код 200)."""
        response = self.client.get(reverse('market:home'))
        self.assertEqual(response.status_code, 200)
    
    def test_home_page_contains_item(self):
        """Проверяем, что на главной есть наша тестовая вещь."""
        response = self.client.get(reverse('market:home'))
        self.assertContains(response, 'Тестовая вещь')
    
    def test_home_page_template(self):
        """Проверяем, что используется правильный шаблон."""
        response = self.client.get(reverse('market:home'))
        self.assertTemplateUsed(response, 'market/home.html')


class ItemDetailViewTest(TestCase):
    """Тесты для страницы одной вещи."""
    
    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name='Тест')
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.item = Item.objects.create(
            title='Детальная вещь',
            description='Описание детальной вещи',
            category=self.category,
            owner=self.user,
            status='available'
        )
    
    def test_item_detail_status_code(self):
        """Проверяем, что страница вещи открывается."""
        response = self.client.get(reverse('market:item_detail', args=[self.item.id]))
        self.assertEqual(response.status_code, 200)
    
    def test_item_detail_contains_title(self):
        """Проверяем, что на странице есть название вещи."""
        response = self.client.get(reverse('market:item_detail', args=[self.item.id]))
        self.assertContains(response, 'Детальная вещь')


class AddItemViewTest(TestCase):
    """Тесты для страницы добавления вещи (проверка авторизации)."""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
    
    def test_add_item_requires_login(self):
        """Проверяем, что неавторизованный пользователь не может добавить вещь."""
        response = self.client.get(reverse('market:add_item'))
        # Должен перенаправить на страницу входа (код 302)
        self.assertEqual(response.status_code, 302)
    
    def test_add_item_allows_logged_in_user(self):
        """Проверяем, что авторизованный пользователь может открыть форму."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('market:add_item'))
        self.assertEqual(response.status_code, 200)


class AboutViewTest(TestCase):
    """Тесты для страницы 'О нас'."""
    
    def test_about_page_status_code(self):
        """Проверяем, что страница 'О нас' открывается."""
        response = self.client.get(reverse('market:about'))
        self.assertEqual(response.status_code, 200)
    
    def test_about_page_contains_text(self):
        """Проверяем, что на странице есть текст о проекте."""
        response = self.client.get(reverse('market:about'))
        self.assertContains(response, 'Жемчужинка')


from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Category, Item


class HomeViewTest(TestCase):
    """Тесты для главной страницы."""
    
    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name='Тест')
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.item = Item.objects.create(
            title='Тестовая вещь',
            description='Описание',
            category=self.category,
            owner=self.user,
            status='available'
        )
    
    def test_home_page_status_code(self):
        """Главная страница открывается (код 200)."""
        response = self.client.get(reverse('market:home'))
        self.assertEqual(response.status_code, 200)
    
    def test_home_page_contains_item(self):
        """На главной есть наша тестовая вещь."""
        response = self.client.get(reverse('market:home'))
        self.assertContains(response, 'Тестовая вещь')
    
    def test_home_page_template(self):
        """Используется правильный шаблон."""
        response = self.client.get(reverse('market:home'))
        self.assertTemplateUsed(response, 'market/home.html')


class ItemDetailViewTest(TestCase):
    """Тесты для страницы одной вещи."""
    
    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name='Тест')
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.item = Item.objects.create(
            title='Детальная вещь',
            description='Описание детальной вещи',
            category=self.category,
            owner=self.user,
            status='available'
        )
    
    def test_item_detail_status_code(self):
        """Страница вещи открывается."""
        response = self.client.get(reverse('market:item_detail', args=[self.item.id]))
        self.assertEqual(response.status_code, 200)
    
    def test_item_detail_contains_title(self):
        """На странице есть название вещи."""
        response = self.client.get(reverse('market:item_detail', args=[self.item.id]))
        self.assertContains(response, 'Детальная вещь')


class AddItemViewTest(TestCase):
    """Тесты для страницы добавления вещи (проверка авторизации)."""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
    
    def test_add_item_requires_login(self):
        """Неавторизованный пользователь не может добавить вещь."""
        response = self.client.get(reverse('market:add_item'))
        self.assertEqual(response.status_code, 302)  # Перенаправление на вход
    
    def test_add_item_allows_logged_in_user(self):
        """Авторизованный пользователь может открыть форму."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('market:add_item'))
        self.assertEqual(response.status_code, 200)


class AboutViewTest(TestCase):
    """Тесты для страницы 'О нас'."""
    
    def test_about_page_status_code(self):
        """Страница 'О нас' открывается."""
        response = self.client.get(reverse('market:about'))
        self.assertEqual(response.status_code, 200)
    
    def test_about_page_contains_text(self):
        """На странице есть текст о проекте."""
        response = self.client.get(reverse('market:about'))
        self.assertContains(response, 'Жемчужинка')


from .forms import ItemForm, RegisterForm


class ItemFormTest(TestCase):
    """Тесты для формы добавления вещи."""
    
    def setUp(self):
        self.category = Category.objects.create(name='Тест')
        self.user = User.objects.create_user(username='testuser', password='testpass123')
    
    def test_item_form_valid(self):
        """Форма принимает правильные данные."""
        form_data = {
            'title': 'Новая вещь',
            'description': 'Описание новой вещи',
            'category': self.category.id,
        }
        form = ItemForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_item_form_missing_title(self):
        """Форма не принимает данные без названия."""
        form_data = {
            'title': '',
            'description': 'Описание',
            'category': self.category.id,
        }
        form = ItemForm(data=form_data)
        self.assertFalse(form.is_valid())


class RegisterFormTest(TestCase):
    """Тесты для формы регистрации."""
    
    def test_register_form_valid(self):
        """Форма регистрации принимает правильные данные."""
        form_data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        }
        form = RegisterForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_register_form_password_mismatch(self):
        """Форма не принимает разные пароли."""
        form_data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password1': 'StrongPass123!',
            'password2': 'DifferentPass456!',
        }
        form = RegisterForm(data=form_data)
        self.assertFalse(form.is_valid())