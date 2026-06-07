from django import forms
from django.core.exceptions import ValidationError
from .models import ServiceRequest, Appeal, News, Category, Comment, ChatMessage


class ServiceRequestForm(forms.ModelForm):
    """Форма для создания заявок с динамическими полями в зависимости от категории услуги"""

    class Meta:
        model = ServiceRequest
        fields = ['service_category', 'service_subtype', 'full_name', 'address',
                  'phone', 'email', 'description']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Иванов Иван Иванович'
            }),
            'address': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'ул. Ленина, д. 10, кв. 25'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+7 (999) 123-45-67'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'example@mail.ru'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Подробно опишите ваш запрос...'
            }),
        }
        labels = {
            'service_category': 'Категория услуги*',
            'service_subtype': 'Тип услуги*',
            'full_name': 'ФИО заявителя*',
            'address': 'Адрес проживания*',
            'phone': 'Телефон*',
            'email': 'Электронная почта',
            'description': 'Подробное описание*',
        }

    def __init__(self, *args, **kwargs):
        service_category = kwargs.pop('service_category', None)
        super().__init__(*args, **kwargs)

        # Устанавливаем начальные значения полей выбора
        if service_category:
            self.fields['service_category'].initial = service_category
            self.fields['service_category'].widget.attrs['readonly'] = True
            self.fields['service_category'].widget.attrs['class'] = 'form-control-plaintext'

            # Устанавливаем правильные choices для подтипа в зависимости от категории
            if service_category == 'certificates':
                self.fields['service_subtype'] = forms.ChoiceField(
                    choices=ServiceRequest.CERTIFICATE_TYPES,
                    label='Тип справки*',
                    widget=forms.Select(attrs={'class': 'form-select'})
                )

            elif service_category == 'housing':
                self.fields['service_subtype'] = forms.ChoiceField(
                    choices=ServiceRequest.HOUSING_TYPES,
                    label='Тип жилищного вопроса*',
                    widget=forms.Select(attrs={'class': 'form-select'})
                )

            elif service_category == 'land':
                self.fields['service_subtype'] = forms.ChoiceField(
                    choices=ServiceRequest.LAND_TYPES,
                    label='Тип земельного вопроса*',
                    widget=forms.Select(attrs={'class': 'form-select'})
                )

            elif service_category == 'social':
                self.fields['service_subtype'] = forms.ChoiceField(
                    choices=ServiceRequest.SOCIAL_TYPES,
                    label='Тип социальной поддержки*',
                    widget=forms.Select(attrs={'class': 'form-select'})
                )

        # Динамически добавляем поля в зависимости от категории услуги
        self._add_dynamic_fields(service_category)

    def _add_dynamic_fields(self, service_category):
        """Добавляем динамические поля в зависимости от категории услуги"""
        if service_category == 'certificates':
            self.fields['certificate_purpose'] = forms.CharField(
                label='Цель получения справки*',
                widget=forms.Textarea(attrs={
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': 'Для чего вам нужна эта справка?'
                }),
                required=True
            )

        elif service_category == 'housing':
            self.fields['housing_square'] = forms.DecimalField(
                label='Площадь жилья (кв.м)*',
                widget=forms.NumberInput(attrs={
                    'class': 'form-control',
                    'step': '0.01'
                }),
                required=True
            )
            self.fields['family_members'] = forms.IntegerField(
                label='Количество членов семьи*',
                widget=forms.NumberInput(attrs={
                    'class': 'form-control'
                }),
                required=True,
                min_value=1
            )

        elif service_category == 'land':
            self.fields['land_area'] = forms.DecimalField(
                label='Площадь участка (соток)*',
                widget=forms.NumberInput(attrs={
                    'class': 'form-control',
                    'step': '0.01'
                }),
                required=True
            )
            self.fields['cadastral_number'] = forms.CharField(
                label='Кадастровый номер',
                widget=forms.TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': '77:01:0001001:123'
                }),
                required=False
            )

        elif service_category == 'social':
            self.fields['monthly_income'] = forms.DecimalField(
                label='Среднемесячный доход семьи (руб.)*',
                widget=forms.NumberInput(attrs={
                    'class': 'form-control',
                    'step': '0.01'
                }),
                required=True
            )
            self.fields['special_category'] = forms.CharField(
                label='Особая категория*',
                widget=forms.TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'Ветеран, многодетная семья, инвалид и т.д.'
                }),
                required=True
            )

        # Поля для загрузки документов (для всех категорий)
        self.fields['document1'] = forms.FileField(
            label='Документ 1',
            widget=forms.FileInput(attrs={
                'class': 'form-control'
            }),
            required=False
        )
        self.fields['document2'] = forms.FileField(
            label='Документ 2',
            widget=forms.FileInput(attrs={
                'class': 'form-control'
            }),
            required=False
        )
        self.fields['document3'] = forms.FileField(
            label='Документ 3',
            widget=forms.FileInput(attrs={
                'class': 'form-control'
            }),
            required=False
        )

    def clean_full_name(self):
        """Валидация ФИО"""
        full_name = self.cleaned_data.get('full_name')
        if len(full_name.split()) < 2:
            raise ValidationError('Укажите полные ФИО (Фамилия Имя Отчество)')
        return full_name

    def clean_phone(self):
        """Валидация телефона"""
        phone = self.cleaned_data.get('phone')
        # Простая проверка на минимальную длину
        if len(phone) < 7:
            raise ValidationError('Введите корректный номер телефона')
        return phone

    def clean(self):
        """Общая валидация формы"""
        cleaned_data = super().clean()
        service_category = cleaned_data.get('service_category')

        # Дополнительная валидация в зависимости от категории
        if service_category == 'certificates':
            if not cleaned_data.get('certificate_purpose'):
                self.add_error('certificate_purpose', 'Укажите цель получения справки')

        elif service_category == 'housing':
            if not cleaned_data.get('housing_square') or cleaned_data.get('housing_square') <= 0:
                self.add_error('housing_square', 'Укажите корректную площадь жилья')
            if not cleaned_data.get('family_members') or cleaned_data.get('family_members') <= 0:
                self.add_error('family_members', 'Укажите корректное количество членов семьи')

        elif service_category == 'land':
            # Проверяем только если поле существует
            if 'land_area' in cleaned_data and (
                    not cleaned_data.get('land_area') or cleaned_data.get('land_area') <= 0):
                self.add_error('land_area', 'Укажите корректную площадь участка')

        elif service_category == 'social':
            if not cleaned_data.get('monthly_income'):
                self.add_error('monthly_income', 'Укажите среднемесячный доход')
            if not cleaned_data.get('special_category'):
                self.add_error('special_category', 'Укажите особую категорию')

        return cleaned_data


class AdminServiceRequestForm(forms.ModelForm):
    """Форма для администрирования заявок (доступна только админам)"""

    class Meta:
        model = ServiceRequest
        fields = ['service_category', 'service_subtype', 'full_name', 'address',
                  'phone', 'email', 'description', 'certificate_purpose',
                  'housing_square', 'family_members', 'land_area',
                  'cadastral_number', 'monthly_income', 'special_category',
                  'status', 'admin_notes', 'assigned_to', 'is_archived']
        widgets = {
            'service_category': forms.Select(attrs={'class': 'form-select'}),
            'service_subtype': forms.TextInput(attrs={'class': 'form-control'}),
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'certificate_purpose': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'housing_square': forms.NumberInput(attrs={'class': 'form-control'}),
            'family_members': forms.NumberInput(attrs={'class': 'form-control'}),
            'land_area': forms.NumberInput(attrs={'class': 'form-control'}),
            'cadastral_number': forms.TextInput(attrs={'class': 'form-control'}),
            'monthly_income': forms.NumberInput(attrs={'class': 'form-control'}),
            'special_category': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'admin_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'assigned_to': forms.Select(attrs={'class': 'form-select'}),
            'is_archived': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        service_category = kwargs.pop('service_category', None)
        super().__init__(*args, **kwargs)

        if service_category:
            self.fields['service_category'].initial = service_category
            self.fields['service_category'].widget.attrs['readonly'] = True
            self.fields['service_category'].widget.attrs['class'] = 'form-control-plaintext'

            # Динамически добавляем поля в зависимости от категории услуги
            self._add_dynamic_fields(service_category)

    def _add_dynamic_fields(self, service_category):
        """Добавляем динамические поля в зависимости от категории услуги"""
        # Удаляем все динамические поля сначала
        dynamic_fields = ['certificate_purpose', 'housing_square', 'family_members',
                          'land_area', 'cadastral_number', 'monthly_income', 'special_category']
        for field in dynamic_fields:
            if field in self.fields:
                del self.fields[field]

        # Добавляем только нужные поля
        if service_category == 'certificates':
            self.fields['certificate_purpose'] = forms.CharField(
                label='Цель получения справки*',
                widget=forms.Textarea(attrs={
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': 'Для чего вам нужна эта справка?'
                }),
                required=True
            )

        elif service_category == 'housing':
            self.fields['housing_square'] = forms.DecimalField(
                label='Площадь жилья (кв.м)*',
                widget=forms.NumberInput(attrs={
                    'class': 'form-control',
                    'step': '0.01'
                }),
                required=True
            )
            self.fields['family_members'] = forms.IntegerField(
                label='Количество членов семьи*',
                widget=forms.NumberInput(attrs={
                    'class': 'form-control'
                }),
                required=True,
                min_value=1
            )

        elif service_category == 'land':
            self.fields['land_area'] = forms.DecimalField(
                label='Площадь участка (соток)*',
                widget=forms.NumberInput(attrs={
                    'class': 'form-control',
                    'step': '0.01'
                }),
                required=True
            )
            self.fields['cadastral_number'] = forms.CharField(
                label='Кадастровый номер',
                widget=forms.TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': '77:01:0001001:123'
                }),
                required=False
            )

        elif service_category == 'social':
            self.fields['monthly_income'] = forms.DecimalField(
                label='Среднемесячный доход семьи (руб.)*',
                widget=forms.NumberInput(attrs={
                    'class': 'form-control',
                    'step': '0.01'
                }),
                required=True
            )
            self.fields['special_category'] = forms.CharField(
                label='Особая категория*',
                widget=forms.TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'Ветеран, многодетная семья, инвалид и т.д.'
                }),
                required=True
            )

        # Поля для загрузки документов (для всех категорий)
        self.fields['document1'] = forms.FileField(
            label='Документ 1',
            widget=forms.FileInput(attrs={
                'class': 'form-control'
            }),
            required=False
        )
        self.fields['document2'] = forms.FileField(
            label='Документ 2',
            widget=forms.FileInput(attrs={
                'class': 'form-control'
            }),
            required=False
        )
        self.fields['document3'] = forms.FileField(
            label='Документ 3',
            widget=forms.FileInput(attrs={
                'class': 'form-control'
            }),
            required=False
        )


class AppealForm(forms.ModelForm):
    class Meta:
        model = Appeal
        fields = ['title', 'text']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Кратко опишите тему обращения'
            }),
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Подробно опишите вашу проблему или вопрос...'
            }),
        }
        labels = {
            'title': 'Тема обращения',
            'text': 'Текст обращения',
        }


class NewsForm(forms.ModelForm):
    """Форма для создания и редактирования новостей"""
    class Meta:
        model = News
        fields = ['title', 'content', 'category', 'image', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите заголовок'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 10, 'placeholder': 'Введите текст новости'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'title': 'Заголовок',
            'content': 'Содержание',
            'category': 'Категория',
            'image': 'Изображение',
            'is_published': 'Опубликовать сразу',
        }


class CommentForm(forms.ModelForm):
    """Форма для добавления комментариев к новостям"""
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Напишите ваш комментарий...'}),
        }
        labels = {
            'text': 'Ваш комментарий',
        }


class ChatMessageForm(forms.ModelForm):
    """Форма для отправки сообщения в чат поддержки"""
    class Meta:
        model = ChatMessage
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Напишите ваше сообщение...'
            }),
        }
        labels = {
            'message': 'Сообщение',
        }