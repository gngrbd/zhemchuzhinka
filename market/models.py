from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    """Категория вещи (Одежда, Электроника, Книги и т.д.)"""
    name = models.CharField(
        max_length=100,
        verbose_name="Название категории",
        help_text="Например: Одежда, Электроника, Книги"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание категории",
        help_text="Необязательное описание"
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"


class Tag(models.Model):
    """Тег для вещи (Винтаж, Новое, Ручная работа и т.д.)"""
    name = models.CharField(
        max_length=50,
        verbose_name="Название тега",
        help_text="Например: Винтаж, Новое, Детское"
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"


class Item(models.Model):
    """Вещь, которую можно обменять"""
    STATUS_CHOICES = [
        ('available', 'Доступна для обмена'),
        ('in_process', 'В процессе обмена'),
        ('exchanged', 'Обменяна'),
    ]

    title = models.CharField(
        max_length=200,
        verbose_name="Название вещи",
        help_text="Например: Велосипед, Книга, Куртка"
    )
    description = models.TextField(
        verbose_name="Описание",
        help_text="Подробное описание вещи"
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="Категория",
        help_text="Выберите категорию"
    )
    tags = models.ManyToManyField(
        Tag,
        blank=True,
        related_name='items',
        verbose_name="Теги",
        help_text="Можно выбрать несколько тегов"
    )
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="Владелец",
        help_text="Пользователь, который владеет вещью"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='available',
        verbose_name="Статус",
        help_text="Текущий статус вещи"
    )
    image_url = models.URLField(
        blank=True,
        verbose_name="Ссылка на фото",
        help_text="URL изображения вещи"
    )
    exchange_wishlist = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="На что хочу обменять",
        help_text="Например: органайзер, книги или настольная игра"
    )
    allow_money = models.BooleanField(
        default=False,
        verbose_name="Возможен обмен на деньги"
    )
    price = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Цена (₽)",
        help_text="Оставьте пустым, если интересен только обмен"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата добавления",
        help_text="Когда добавлена вещь"
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Вещь"
        verbose_name_plural = "Вещи"
        ordering = ['-created_at']


class ExchangeRequest(models.Model):
    """Заявка на обмен вещами между пользователями"""
    STATUS_CHOICES = [
        ('pending', 'На рассмотрении'),
        ('accepted', 'Принят'),
        ('rejected', 'Отклонен'),
    ]

    offered_item = models.ForeignKey(
        Item,
        on_delete=models.CASCADE,
        related_name='offered_requests',
        verbose_name="Предлагаемая вещь",
        help_text="Вещь, которую я предлагаю"
    )
    wanted_item = models.ForeignKey(
        Item,
        on_delete=models.CASCADE,
        related_name='wanted_requests',
        verbose_name="Желаемая вещь",
        help_text="Вещь, которую я хочу получить"
    )
    from_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_requests',
        verbose_name="Отправитель",
        help_text="Пользователь, который отправил заявку"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="Статус заявки",
        help_text="Текущий статус заявки"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания заявки",
        help_text="Когда создана заявка"
    )
    comment = models.TextField(
        blank=True,
        verbose_name="Комментарий",
        help_text="Дополнительная информация к обмену"
    )

    def __str__(self):
        return f"Обмен: {self.offered_item} ↔ {self.wanted_item}"

    class Meta:
        verbose_name = "Заявка на обмен"
        verbose_name_plural = "Заявки на обмен"
        ordering = ['-created_at']