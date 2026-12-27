from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Category, Tag, Item, ExchangeRequest
from .forms import ItemForm, RegisterForm


# ---------- ТЕСТЫ МОДЕЛЕЙ ----------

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
            description='Тестовое описание',
            owner=self.user,
            category=self.category,
            status='available'
        )
        item.full_clean()


class ExchangeRequestModelTest(TestCase):
    """Тесты для модели ExchangeRequest."""

    def setUp(self):
        self.user_one = User.objects.create_user(username='user1', password='testpass123')
        self.user_two = User.objects.create_user(username='user2', password='testpass123')
        self.category = Category.objects.create(name='Книги')
        self.item_one = Item.objects.create(
            title='Книга 1',
            description='Описание 1',
            category=self.category,
            owner=self.user_one,
            status='available'
        )
        self.item_two = Item.objects.create(
            title='Книга 2',
            description='Описание 2',
            category=self.category,
            owner=self.user_two,
            status='available'
        )

    def test_create_exchange_request_and_str(self):
        """Проверяем создание заявки на обмен и её строковое представление."""
        req = ExchangeRequest.objects.create(
            from_user=self.user_two,
            offered_item=self.item_two,
            wanted_item=self.item_one,
            status='pending'
        )
        self.assertEqual(req.status, 'pending')
        self.assertIn(self.item_two.title, str(req))
        self.assertIn(self.item_one.title, str(req))


# ---------- ТЕСТЫ ФОРМ ----------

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


# ---------- ТЕСТЫ ПРЕДСТАВЛЕНИЙ (VIEWS) ----------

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
        self.exchanged_item = Item.objects.create(
            title='Обменянная вещь',
            description='Скрытый лот',
            category=self.category,
            owner=self.user,
            status='exchanged'
        )

    def test_home_page_status_code(self):
        """Главная страница открывается (код 200)."""
        response = self.client.get(reverse('market:home'))
        self.assertEqual(response.status_code, 200)

    def test_home_page_contains_item(self):
        """На главной отображается доступная вещь."""
        response = self.client.get(reverse('market:home'))
        self.assertContains(response, 'Тестовая вещь')

    def test_home_page_hides_exchanged_item(self):
        """Обменянная вещь не отображается в каталоге."""
        response = self.client.get(reverse('market:home'))
        self.assertNotContains(response, 'Обменянная вещь')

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


class ItemCrudViewsTest(TestCase):
    """Тесты добавления, редактирования и удаления вещей."""

    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name='Одежда')
        self.owner = User.objects.create_user(username='owner', password='testpass123')
        self.other_user = User.objects.create_user(username='other', password='testpass123')
        self.item = Item.objects.create(
            title='Куртка',
            description='Тёплая куртка',
            category=self.category,
            owner=self.owner,
            status='available'
        )

    def test_add_item_requires_login(self):
        """Неавторизованный пользователь не может открыть форму добавления."""
        response = self.client.get(reverse('market:add_item'))
        self.assertEqual(response.status_code, 302)

    def test_add_item_get_logged_in(self):
        """Авторизованный пользователь может открыть форму добавления."""
        self.client.login(username='owner', password='testpass123')
        response = self.client.get(reverse('market:add_item'))
        self.assertEqual(response.status_code, 200)

    def test_add_item_post_valid(self):
        """Авторизованный пользователь может добавить новую вещь."""
        self.client.login(username='owner', password='testpass123')
        response = self.client.post(reverse('market:add_item'), {
            'title': 'Шарф',
            'description': 'Шерстяной шарф',
            'category': self.category.id,
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Item.objects.filter(title='Шарф', owner=self.owner).exists())

    def test_add_item_post_invalid(self):
        """Пустое название не создаёт новую вещь."""
        self.client.login(username='owner', password='testpass123')
        response = self.client.post(reverse('market:add_item'), {
            'title': '',
            'description': 'Без названия',
            'category': self.category.id,
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Item.objects.filter(description='Без названия').exists())

    def test_edit_item_owner_get_and_post(self):
        """Владелец может открыть форму редактирования и обновить вещь."""
        self.client.login(username='owner', password='testpass123')
        get_response = self.client.get(reverse('market:edit_item', args=[self.item.id]))
        self.assertEqual(get_response.status_code, 200)

        post_response = self.client.post(reverse('market:edit_item', args=[self.item.id]), {
            'title': 'Зимняя куртка',
            'description': 'Обновлённое описание',
            'category': self.category.id,
        })
        self.assertEqual(post_response.status_code, 302)
        self.item.refresh_from_db()
        self.assertEqual(self.item.title, 'Зимняя куртка')

    def test_edit_item_other_user_blocked(self):
        """Чужой пользователь не может редактировать чужую вещь."""
        self.client.login(username='other', password='testpass123')
        response = self.client.get(reverse('market:edit_item', args=[self.item.id]))
        self.assertIn(response.status_code, (302, 404))

    def test_delete_item_owner_get_and_post(self):
        """Владелец может открыть подтверждение и удалить свою вещь."""
        self.client.login(username='owner', password='testpass123')
        get_response = self.client.get(reverse('market:delete_item', args=[self.item.id]))
        self.assertEqual(get_response.status_code, 200)

        post_response = self.client.post(reverse('market:delete_item', args=[self.item.id]))
        self.assertEqual(post_response.status_code, 302)
        self.assertFalse(Item.objects.filter(id=self.item.id).exists())

    def test_delete_item_other_user_blocked(self):
        """Чужой пользователь не может удалить чужую вещь."""
        self.client.login(username='other', password='testpass123')
        response = self.client.post(reverse('market:delete_item', args=[self.item.id]))
        self.assertIn(response.status_code, (302, 404))
        self.assertTrue(Item.objects.filter(id=self.item.id).exists())


class AuthAndProfileViewsTest(TestCase):
    """Тесты регистрации, входа, выхода и личного кабинета."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')

    def test_profile_requires_login(self):
        """Личный кабинет закрыт для неавторизованных пользователей."""
        response = self.client.get(reverse('market:profile'))
        self.assertEqual(response.status_code, 302)

    def test_profile_logged_in(self):
        """Авторизованный пользователь видит свой личный кабинет."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('market:profile'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'testuser')

    def test_register_get_and_post(self):
        """Страница регистрации открывается и создаёт нового пользователя."""
        get_response = self.client.get(reverse('market:register'))
        self.assertEqual(get_response.status_code, 200)

        post_response = self.client.post(reverse('market:register'), {
            'username': 'newuser',
            'email': 'new@example.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertEqual(post_response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_login_get_and_post(self):
        """Проверяем вход с верным и неверным паролем."""
        get_response = self.client.get(reverse('market:login'))
        self.assertEqual(get_response.status_code, 200)

        bad_response = self.client.post(reverse('market:login'), {
            'username': 'testuser',
            'password': 'wrongpassword',
        })
        self.assertFalse(bad_response.wsgi_request.user.is_authenticated)

        ok_response = self.client.post(reverse('market:login'), {
            'username': 'testuser',
            'password': 'testpass123',
        })
        self.assertEqual(ok_response.status_code, 302)
        self.assertTrue(ok_response.wsgi_request.user.is_authenticated)

    def test_logout_redirects(self):
        """Выход из аккаунта сбрасывает сессию и перенаправляет."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('market:logout'))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        response = self.client.get(reverse('market:logout'))


class ExchangeViewsTest(TestCase):
    """Тесты создания, принятия и отклонения заявок на обмен."""

    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name='Хобби')
        self.owner = User.objects.create_user(username='owner', password='testpass123')
        self.sender = User.objects.create_user(username='sender', password='testpass123')
        self.wanted_item = Item.objects.create(
            title='Гитара',
            description='Акустическая гитара',
            category=self.category,
            owner=self.owner,
            status='available'
        )
        self.offered_item = Item.objects.create(
            title='Синтезатор',
            description='Компактный синтезатор',
            category=self.category,
            owner=self.sender,
            status='available'
        )

    def test_create_exchange_request_get_and_post(self):
        """Пользователь может открыть форму обмена и отправить заявку."""
        self.client.login(username='sender', password='testpass123')
        get_response = self.client.get(
            reverse('market:create_exchange_request', args=[self.wanted_item.id])
        )
        self.assertEqual(get_response.status_code, 200)

        post_response = self.client.post(
            reverse('market:create_exchange_request', args=[self.wanted_item.id]),
            {
                'offered_item': self.offered_item.id,
                'comment': 'Готов обменяться!',
            }
        )
        self.assertEqual(post_response.status_code, 302)
        self.assertTrue(
            ExchangeRequest.objects.filter(
                from_user=self.sender,
                offered_item=self.offered_item,
                wanted_item=self.wanted_item
            ).exists()
        )

    def test_accept_exchange_request(self):
        """Принятие заявки переводит заявку в accepted, а обе вещи — в exchanged."""
        req = ExchangeRequest.objects.create(
            from_user=self.sender,
            offered_item=self.offered_item,
            wanted_item=self.wanted_item,
            status='pending'
        )
        self.client.login(username='owner', password='testpass123')
        response = self.client.post(
            reverse('market:respond_exchange_request', args=[req.id, 'accept'])
        )
        self.assertEqual(response.status_code, 302)

        req.refresh_from_db()
        self.offered_item.refresh_from_db()
        self.wanted_item.refresh_from_db()
        self.assertEqual(req.status, 'accepted')
        self.assertEqual(self.offered_item.status, 'exchanged')
        self.assertEqual(self.wanted_item.status, 'exchanged')

    def test_reject_exchange_request(self):
        """Отклонение заявки переводит её в rejected, а вещи остаются доступными."""
        req = ExchangeRequest.objects.create(
            from_user=self.sender,
            offered_item=self.offered_item,
            wanted_item=self.wanted_item,
            status='pending'
        )
        self.client.login(username='owner', password='testpass123')
        response = self.client.post(
            reverse('market:respond_exchange_request', args=[req.id, 'reject'])
        )
        self.assertEqual(response.status_code, 302)

        req.refresh_from_db()
        self.offered_item.refresh_from_db()
        self.wanted_item.refresh_from_db()
        self.assertEqual(req.status, 'rejected')
        self.assertEqual(self.offered_item.status, 'available')
        self.assertEqual(self.wanted_item.status, 'available')

    def test_respond_exchange_request_non_owner_returns_404(self):
        """Посторонний пользователь не может принять чужую заявку."""
        req = ExchangeRequest.objects.create(
            from_user=self.sender,
            offered_item=self.offered_item,
            wanted_item=self.wanted_item,
            status='pending'
        )
        self.client.login(username='sender', password='testpass123')
        response = self.client.post(
            reverse('market:respond_exchange_request', args=[req.id, 'accept'])
        )
        self.assertEqual(response.status_code, 404)

        