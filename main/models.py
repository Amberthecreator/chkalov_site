from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone


class ServiceRequest(models.Model):
    """Модель заявки на услугу"""

    # Статусы заявки
    STATUS_CHOICES = [
        ('pending', 'В обработке'),
        ('in_progress', 'В работе'),
        ('completed', 'Выполнено'),
        ('rejected', 'Отклонено'),
    ]

    # Основные категории услуг
    SERVICE_CATEGORIES = [
        ('certificates', 'Справки и документы'),
        ('housing', 'Жилищные вопросы'),
        ('land', 'Земельные вопросы'),
        ('social', 'Социальная поддержка'),
    ]

    # Подтипы для каждой категории
    CERTIFICATE_TYPES = [
        ('family_composition', 'Справка о составе семьи'),
        ('house_book', 'Выписка из домовой книги'),
        ('residence', 'Справка о месте жительства'),
        ('archive', 'Архивные справки'),
        ('other_certificate', 'Другая справка'),
    ]

    HOUSING_TYPES = [
        ('queue', 'Постановка на очередь'),
        ('subsidy', 'Субсидии на ЖКУ'),
        ('repair', 'Капитальный ремонт'),
        ('improvement', 'Благоустройство дворов'),
        ('other_housing', 'Другой жилищный вопрос'),
    ]

    LAND_TYPES = [
        ('allocation', 'Выдел земельного участка'),
        ('construction', 'Разрешение на строительство'),
        ('surveying', 'Межевание земель'),
        ('cadastral', 'Кадастровый учет'),
        ('other_land', 'Другой земельный вопрос'),
    ]

    SOCIAL_TYPES = [
        ('benefits', 'Пособия и выплаты'),
        ('veterans', 'Льготы ветеранам'),
        ('large_family', 'Поддержка многодетных'),
        ('contract', 'Социальный контракт'),
        ('other_social', 'Другая социальная поддержка'),
    ]

    # Основные поля
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Пользователь',
        related_name='service_requests'
    )

    service_category = models.CharField(
        max_length=50,
        choices=SERVICE_CATEGORIES,
        verbose_name='Категория услуги',
        help_text='Выберите категорию услуги'
    )

    service_subtype = models.CharField(
        max_length=50,
        verbose_name='Конкретный тип услуги',
        help_text='Укажите конкретный тип услуги',
        blank=True,
        null=True
    )

    full_name = models.CharField(
        max_length=200,
        verbose_name='ФИО заявителя',
        blank=True,
        null=True
    )

    address = models.CharField(
        max_length=300,
        verbose_name='Адрес проживания',
        help_text='Укажите полный адрес проживания',
        blank=True,
        null=True
    )

    phone = models.CharField(
        max_length=20,
        verbose_name='Номер телефона',
        blank=True,
        null=True
    )

    email = models.EmailField(
        verbose_name='Электронная почта',
        blank=True,
        null=True
    )

    description = models.TextField(
        verbose_name='Подробное описание запроса',
        help_text='Опишите детали вашего запроса'
    )

    # Дополнительные поля для разных категорий услуг
    certificate_purpose = models.TextField(
        verbose_name='Цель получения справки',
        blank=True,
        null=True
    )

    housing_square = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        verbose_name='Площадь жилья (кв.м)',
        blank=True,
        null=True
    )

    family_members = models.IntegerField(
        verbose_name='Количество членов семьи',
        blank=True,
        null=True
    )

    land_area = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Площадь участка (соток)',
        blank=True,
        null=True
    )

    cadastral_number = models.CharField(
        max_length=50,
        verbose_name='Кадастровый номер',
        blank=True,
        null=True
    )

    monthly_income = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Среднемесячный доход семьи',
        blank=True,
        null=True
    )

    special_category = models.CharField(
        max_length=100,
        verbose_name='Особая категория',
        blank=True,
        null=True,
        help_text='Ветеран, многодетная семья, инвалид и т.д.'
    )

    document1 = models.FileField(
        upload_to='service_documents/',
        verbose_name='Документ 1',
        blank=True,
        null=True
    )

    document2 = models.FileField(
        upload_to='service_documents/',
        verbose_name='Документ 2',
        blank=True,
        null=True
    )

    document3 = models.FileField(
        upload_to='service_documents/',
        verbose_name='Документ 3',
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Статус заявки'
    )

    admin_notes = models.TextField(
        verbose_name='Примечания администратора',
        blank=True,
        null=True
    )

    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        verbose_name='Исполнитель',
        blank=True,
        null=True,
        related_name='assigned_requests'
    )

    is_archived = models.BooleanField(
        default=False,
        verbose_name='В архиве'
    )

    class Meta:
        verbose_name = 'Заявка на услугу'
        verbose_name_plural = 'Заявки на услуги'
        ordering = ['-created_at']
        permissions = [
            ("can_view_all_requests", "Может просматривать все заявки"),
            ("can_change_status", "Может изменять статус заявки"),
        ]
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['service_category', 'status']),
            models.Index(fields=['service_category', 'service_subtype']),
        ]

    def __str__(self):
        return f"Заявка #{self.id}: {self.get_service_category_display()} - {self.full_name}"

    def get_absolute_url(self):
        return reverse('service_request_detail', kwargs={'pk': self.pk})

    def get_subtype_choices(self):
        if self.service_category == 'certificates':
            return self.CERTIFICATE_TYPES
        elif self.service_category == 'housing':
            return self.HOUSING_TYPES
        elif self.service_category == 'land':
            return self.LAND_TYPES
        elif self.service_category == 'social':
            return self.SOCIAL_TYPES
        return []

    def get_subtype_display(self):
        if not self.service_subtype:
            return "Не указано"
        for value, display in self.get_subtype_choices():
            if value == self.service_subtype:
                return display
        return self.service_subtype

    def can_user_edit(self, user):
        if self.status not in ['pending', 'in_progress']:
            return False
        return user.is_staff or user == self.user

    def can_user_delete(self, user):
        return user.is_staff and self.status == 'pending'

    def can_user_view(self, user):
        return user.is_staff or user == self.user

    @property
    def is_pending(self):
        return self.status == 'pending'

    @property
    def is_completed(self):
        return self.status == 'completed'

    @property
    def requires_documents(self):
        return self.service_category in ['certificates', 'social']

    @property
    def display_info(self):
        return {
            'id': self.id,
            'category': self.get_service_category_display(),
            'subtype': self.get_subtype_display(),
            'full_name': self.full_name or 'Не указано',
            'status': self.get_status_display(),
            'created_at': self.created_at.strftime('%d.%m.%Y %H:%M'),
        }


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"


class News(models.Model):
    title = models.CharField(max_length=200, verbose_name="Заголовок")
    content = models.TextField(verbose_name="Содержание")
    pub_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата публикации")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Категория")
    image = models.ImageField(upload_to='news/', blank=True, null=True, verbose_name="Изображение")
    is_published = models.BooleanField(default=True, verbose_name="Опубликовано")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Новость"
        verbose_name_plural = "Новости"
        ordering = ['-pub_date']


class Appeal(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новое'),
        ('in_work', 'В работе'),
        ('done', 'Выполнено'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    title = models.CharField(max_length=200, verbose_name="Тема")
    text = models.TextField(verbose_name="Текст обращения")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', verbose_name="Статус")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    def __str__(self):
        return f"Обращение #{self.id}: {self.title}"

    class Meta:
        verbose_name = "Обращение"
        verbose_name_plural = "Обращения"
        ordering = ['-created_at']


class FavoriteNews(models.Model):
    """Избранные новости пользователя"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь", related_name='favorite_news')
    news = models.ForeignKey(News, on_delete=models.CASCADE, verbose_name="Новость", related_name='favorited_by')
    added_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")

    class Meta:
        unique_together = ('user', 'news')
        verbose_name = "Избранная новость"
        verbose_name_plural = "Избранные новости"
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.user.username} - {self.news.title}"


class Comment(models.Model):
    """Комментарий к новости"""
    news = models.ForeignKey(News, on_delete=models.CASCADE, related_name='comments', verbose_name="Новость")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    text = models.TextField(verbose_name="Текст комментария")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    is_approved = models.BooleanField(default=True, verbose_name="Одобрен")

    class Meta:
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"
        ordering = ['-created_at']

    def __str__(self):
        return f"Комментарий от {self.user.username} к {self.news.title}"


class EmailSubscriber(models.Model):
    """Подписчики на уведомления о новых новостях"""
    email = models.EmailField(unique=True, verbose_name="Email")
    subscribed_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата подписки")
    is_active = models.BooleanField(default=True, verbose_name="Активен")

    class Meta:
        verbose_name = "Подписчик"
        verbose_name_plural = "Подписчики"
        ordering = ['-subscribed_at']

    def __str__(self):
        return self.email


class ChatMessage(models.Model):
    """Сообщение в чате поддержки"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь", related_name='chat_messages')
    message = models.TextField(verbose_name="Текст сообщения")
    is_from_user = models.BooleanField(default=True, verbose_name="От пользователя (True) или от админа (False)")
    is_read = models.BooleanField(default=False, verbose_name="Прочитано админом")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата и время")

    class Meta:
        verbose_name = "Сообщение чата"
        verbose_name_plural = "Сообщения чата"
        ordering = ['created_at']

    def __str__(self):
        return f"Сообщение от {self.user.username} в {self.created_at.strftime('%d.%m.%Y %H:%M')}"

class InstitutionCategory(models.Model):
    """Категория учреждений"""
    name = models.CharField(max_length=200, verbose_name="Название категории")
    slug = models.SlugField(unique=True, verbose_name="URL-идентификатор")
    order = models.IntegerField(default=0, verbose_name="Порядок сортировки")

    class Meta:
        verbose_name = "Категория учреждений"
        verbose_name_plural = "Категории учреждений"
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Institution(models.Model):
    """Учреждение района"""
    category = models.ForeignKey(InstitutionCategory, on_delete=models.CASCADE, related_name='institutions', verbose_name="Категория")
    name = models.CharField(max_length=300, verbose_name="Название учреждения")
    address = models.CharField(max_length=300, verbose_name="Адрес", blank=True, null=True)
    phone = models.CharField(max_length=50, verbose_name="Телефон", blank=True, null=True)
    email = models.EmailField(verbose_name="Email", blank=True, null=True)
    website = models.URLField(verbose_name="Сайт", blank=True, null=True)
    vk_url = models.URLField(verbose_name="Ссылка ВК", blank=True, null=True)
    order = models.IntegerField(default=0, verbose_name="Порядок сортировки")

    class Meta:
        verbose_name = "Учреждение"
        verbose_name_plural = "Учреждения"
        ordering = ['category__order', 'order', 'name']

    def __str__(self):
        return self.name