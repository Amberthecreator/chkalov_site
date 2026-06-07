from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth import login
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.admin.views.decorators import staff_member_required
from django.core.mail import send_mail
from django.conf import settings
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.utils import timezone
from .models import News, Appeal, Category, ServiceRequest, FavoriteNews, EmailSubscriber, ChatMessage
from .forms import AppealForm, ServiceRequestForm, AdminServiceRequestForm, NewsForm, CommentForm, ChatMessageForm
import json


# Главная страница
def home(request):
    news = News.objects.all().order_by('-pub_date')[:6]
    return render(request, 'main/index.html', {'news': news})


# Список всех новостей с ПОИСКОМ
def news_list(request):
    """Список всех новостей с пагинацией, поиском и избранным"""
    all_news = News.objects.all().order_by('-pub_date')

    search_query = request.GET.get('q', '')
    if search_query:
        all_news = all_news.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )

    paginator = Paginator(all_news, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    favorites_ids = []
    if request.user.is_authenticated:
        favorites_ids = FavoriteNews.objects.filter(user=request.user).values_list('news_id', flat=True)

    context = {
        'page_obj': page_obj,
        'favorites_ids': favorites_ids,
        'search_query': search_query,
    }
    return render(request, 'main/news_list.html', context)


# Детальная страница новости с КОММЕНТАРИЯМИ
def news_detail(request, news_id):
    """Детальная страница новости с комментариями"""
    news_item = get_object_or_404(News, id=news_id)

    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = FavoriteNews.objects.filter(user=request.user, news=news_item).exists()

    comments = news_item.comments.filter(is_approved=True).order_by('-created_at')

    if request.method == 'POST' and request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.news = news_item
            comment.user = request.user
            comment.save()
            messages.success(request, 'Комментарий добавлен!')
            return redirect('news_detail', news_id=news_item.id)
    else:
        form = CommentForm()

    context = {
        'news': news_item,
        'is_favorite': is_favorite,
        'comments': comments,
        'form': form,
    }
    return render(request, 'main/news_detail.html', context)


# Услуги
def services(request):
    return render(request, 'main/services.html')


# Документы
def documents(request):
    return render(request, 'main/documents.html')


# Структура администрации (оставляем для обратной совместимости)
def departments(request):
    departments_list = [
        {'name': 'Отдел ЖКХ и благоустройства', 'head': 'Иванов И.И.', 'phone': '222-11-11'},
        {'name': 'Отдел образования', 'head': 'Петрова А.С.', 'phone': '222-22-22'},
        {'name': 'Отдел культуры и спорта', 'head': 'Сидоров В.В.', 'phone': '222-33-33'},
        {'name': 'Отдел социальной защиты', 'head': 'Кузнецова О.П.', 'phone': '222-44-44'},
    ]
    return render(request, 'main/departments.html', {'departments': departments_list})


# Карта района
def map_page(request):
    infrastructure_data = {
        'center': [56.85, 60.6],
        'zoom': 14,
        'objects': [
            {'id': 1, 'name': 'Администрация района', 'coords': [56.85, 60.6], 'type': 'administration', 'iconColor': '#ffc107', 'address': 'ул. Белореченская, 21', 'phone': '+7 (343) 222-22-22', 'hours': 'Пн-Чт 9:00-18:00, Пт 9:00-17:00'},
            {'id': 2, 'name': 'Школа №105', 'coords': [56.84, 60.58], 'type': 'schools', 'iconColor': '#0d6efd', 'address': 'ул. Чкалова, 45', 'phone': '+7 (343) 223-33-33', 'hours': '8:00-18:00'},
            {'id': 3, 'name': 'Больница №3', 'coords': [56.86, 60.62], 'type': 'hospitals', 'iconColor': '#dc3545', 'address': 'ул. Садовая, 78', 'phone': '+7 (343) 224-44-44', 'hours': 'Круглосуточно'},
            {'id': 4, 'name': 'Парк Победы', 'coords': [56.83, 60.59], 'type': 'parks', 'iconColor': '#198754', 'address': 'пр. Космонавтов, 15', 'phone': '', 'hours': '6:00-22:00'},
            {'id': 5, 'name': 'МФЦ Чкаловского района', 'coords': [56.845, 60.595], 'type': 'service', 'iconColor': '#fd7e14', 'address': 'ул. Белинского, 120', 'phone': '+7 (343) 8800-555-3535', 'hours': 'Пн-Сб 8:00-20:00'},
            {'id': 6, 'name': 'Спорткомплекс "Юность"', 'coords': [56.835, 60.605], 'type': 'sport', 'iconColor': '#6f42c1', 'address': 'ул. Фрезеровщиков, 84', 'phone': '+7 (343) 225-55-55', 'hours': '7:00-23:00'}
        ]
    }

    departments_data = {
        'center': [56.85, 60.6],
        'zoom': 15,
        'objects': [
            {'id': 1, 'name': 'Главное здание администрации', 'coords': [56.85, 60.6], 'type': 'main', 'iconColor': '#dc3545', 'address': 'ул. Белореченская, 21', 'department': 'Аппарат администрации', 'phone': '222-00-01', 'head': 'Иванов И.И.'},
            {'id': 2, 'name': 'Отдел ЖКХ и благоустройства', 'coords': [56.852, 60.598], 'type': 'department', 'iconColor': '#6c757d', 'address': 'ул. Белореченская, 25', 'department': 'ЖКХ', 'phone': '222-11-11', 'head': 'Сидоров А.В.'},
            {'id': 3, 'name': 'Отдел образования', 'coords': [56.848, 60.602], 'type': 'department', 'iconColor': '#6c757d', 'address': 'ул. Чкалова, 30', 'department': 'Образование', 'phone': '222-22-22', 'head': 'Петрова А.С.'},
            {'id': 4, 'name': 'Отдел социальной защиты', 'coords': [56.846, 60.595], 'type': 'department', 'iconColor': '#6c757d', 'address': 'ул. Белинского, 15', 'department': 'Соцзащита', 'phone': '222-44-44', 'head': 'Кузнецова О.П.'},
            {'id': 5, 'name': 'Архивный отдел', 'coords': [56.854, 60.604], 'type': 'department', 'iconColor': '#6c757d', 'address': 'ул. Фрезеровщиков, 10', 'department': 'Архив', 'phone': '222-66-66', 'head': 'Николаева Е.В.'}
        ]
    }

    return render(request, 'main/map.html', {
        'infrastructure': infrastructure_data,
        'departments': departments_data,
        'ymaps_loaded': False
    })


# Контакты
def contact(request):
    return render(request, 'main/contact.html')


# Регистрация
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'users/register.html', {'form': form})


# Профиль пользователя
@login_required
def profile(request):
    user = request.user
    user_appeals = Appeal.objects.filter(user=user).order_by('-created_at')
    user_service_requests = ServiceRequest.objects.filter(user=user).order_by('-created_at')
    return render(request, 'users/profile.html', {
        'user': user,
        'appeals': user_appeals,
        'service_requests': user_service_requests
    })


# --- Создание обращения ---
@login_required
def create_appeal(request):
    if request.method == 'POST':
        form = AppealForm(request.POST)
        if form.is_valid():
            appeal = form.save(commit=False)
            appeal.user = request.user
            appeal.save()
            messages.success(request, 'Ваше обращение принято! Номер: #{}'.format(appeal.id))
            return redirect('my_appeals')
    else:
        form = AppealForm()
    return render(request, 'main/create_appeal.html', {'form': form})


# Мои обращения
@login_required
def my_appeals(request):
    appeals = Appeal.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'main/my_appeals.html', {'appeals': appeals})


# ====== СИСТЕМА ЗАЯВОК НА УСЛУГИ ======

@login_required
def service_request_list(request):
    if request.user.is_staff:
        requests_list = ServiceRequest.objects.all().order_by('-created_at')
    else:
        requests_list = ServiceRequest.objects.filter(
            user=request.user
        ).order_by('-created_at')

    status_filter = request.GET.get('status')
    if status_filter:
        requests_list = requests_list.filter(status=status_filter)

    category_filter = request.GET.get('category')
    if category_filter:
        requests_list = requests_list.filter(service_category=category_filter)

    search_query = request.GET.get('q')
    if search_query:
        requests_list = requests_list.filter(
            Q(full_name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(address__icontains=search_query) |
            Q(phone__icontains=search_query)
        )

    paginator = Paginator(requests_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    if not request.user.is_staff:
        pending_count = requests_list.filter(status='pending').count()
        in_progress_count = requests_list.filter(status='in_progress').count()
        completed_count = requests_list.filter(status='completed').count()
    else:
        pending_count = in_progress_count = completed_count = None

    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'search_query': search_query,
        'is_staff': request.user.is_staff,
        'service_categories': ServiceRequest.SERVICE_CATEGORIES,
        'pending_count': pending_count,
        'in_progress_count': in_progress_count,
        'completed_count': completed_count,
    }

    return render(request, 'main/service_requests/user_list.html', context)


@login_required
def service_request_create(request):
    service_category = request.GET.get('type')

    if not service_category:
        messages.error(request, 'Не указан тип услуги. Пожалуйста, выберите услугу на главной странице.')
        return redirect('services')

    valid_categories = [cat[0] for cat in ServiceRequest.SERVICE_CATEGORIES]
    if service_category not in valid_categories:
        messages.error(request, 'Неверный тип услуги.')
        return redirect('services')

    if request.method == 'POST':
        form = ServiceRequestForm(request.POST, request.FILES, service_category=service_category)
        if form.is_valid():
            service_request = form.save(commit=False)
            service_request.user = request.user
            service_request.service_category = service_category
            service_request.save()
            messages.success(request, f'Заявка #{service_request.id} успешно создана! Мы свяжемся с вами в ближайшее время.')
            return redirect('service_request_list')
    else:
        form = ServiceRequestForm(service_category=service_category)

    category_titles = {
        'certificates': 'Заявка на получение справки',
        'housing': 'Заявка по жилищному вопросу',
        'land': 'Заявка по земельному вопросу',
        'social': 'Заявка на социальную поддержку',
    }

    title = category_titles.get(service_category, 'Новая заявка на услугу')

    context = {
        'form': form,
        'title': title,
        'service_category': service_category,
        'service_category_display': dict(ServiceRequest.SERVICE_CATEGORIES).get(service_category)
    }

    return render(request, 'main/service_requests/create.html', context)


@login_required
def service_request_detail(request, pk):
    service_request = get_object_or_404(ServiceRequest, pk=pk)

    if not service_request.can_user_view(request.user):
        messages.error(request, 'У вас нет прав для просмотра этой заявки.')
        return redirect('service_request_list')

    context = {
        'service_request': service_request,
        'can_edit': service_request.can_user_edit(request.user),
        'can_delete': service_request.can_user_delete(request.user),
        'is_staff': request.user.is_staff,
    }

    return render(request, 'main/service_requests/detail.html', context)


@login_required
def service_request_update(request, pk):
    service_request = get_object_or_404(ServiceRequest, pk=pk)

    if not service_request.can_user_edit(request.user):
        messages.error(request, 'У вас нет прав для редактирования этой заявки.')
        return redirect('service_request_detail', pk=pk)

    if request.method == 'POST':
        if request.user.is_staff:
            form = AdminServiceRequestForm(request.POST, request.FILES, instance=service_request)
        else:
            form = ServiceRequestForm(request.POST, request.FILES,
                                      instance=service_request,
                                      service_category=service_request.service_category)

        if form.is_valid():
            form.save()
            messages.success(request, 'Заявка успешно обновлена!')
            return redirect('service_request_detail', pk=service_request.pk)
    else:
        if request.user.is_staff:
            form = AdminServiceRequestForm(instance=service_request)
        else:
            form = ServiceRequestForm(instance=service_request,
                                      service_category=service_request.service_category)

    context = {
        'form': form,
        'service_request': service_request,
        'title': 'Редактирование заявки',
        'is_staff': request.user.is_staff,
    }

    return render(request, 'main/service_requests/update.html', context)


@login_required
def service_request_delete(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для удаления заявок.')
        return redirect('service_request_list')

    service_request = get_object_or_404(ServiceRequest, pk=pk)

    if request.method == 'POST':
        request_id = service_request.id
        service_request.delete()
        messages.success(request, f'Заявка #{request_id} успешно удалена!')
        return redirect('service_request_list')

    context = {
        'service_request': service_request,
        'title': 'Удаление заявки',
    }

    return render(request, 'main/service_requests/delete.html', context)


@login_required
def service_request_admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для доступа к панели управления.')
        return redirect('home')

    total_requests = ServiceRequest.objects.count()
    pending_requests = ServiceRequest.objects.filter(status='pending').count()
    in_progress_requests = ServiceRequest.objects.filter(status='in_progress').count()
    completed_requests = ServiceRequest.objects.filter(status='completed').count()

    from django.db.models import Count
    category_stats = ServiceRequest.objects.values('service_category').annotate(
        count=Count('id')
    ).order_by('-count')

    for stat in category_stats:
        stat['category_display'] = dict(ServiceRequest.SERVICE_CATEGORIES).get(
            stat['service_category'], stat['service_category']
        )

    recent_requests = ServiceRequest.objects.all().order_by('-created_at')[:10]

    from django.utils import timezone
    from datetime import timedelta
    three_days_ago = timezone.now() - timedelta(days=3)
    attention_requests = ServiceRequest.objects.filter(
        status='pending',
        created_at__lt=three_days_ago
    ).order_by('created_at')[:5]

    context = {
        'total_requests': total_requests,
        'pending_requests': pending_requests,
        'in_progress_requests': in_progress_requests,
        'completed_requests': completed_requests,
        'category_stats': category_stats,
        'recent_requests': recent_requests,
        'attention_requests': attention_requests,
        'is_staff': request.user.is_staff,
    }

    return render(request, 'main/service_requests/admin_dashboard.html', context)


# ====== ИЗБРАННЫЕ НОВОСТИ ======

@login_required
def add_to_favorites(request, news_id):
    news = get_object_or_404(News, id=news_id)
    favorite, created = FavoriteNews.objects.get_or_create(user=request.user, news=news)

    if created:
        messages.success(request, f'Новость "{news.title}" добавлена в избранное')
    else:
        messages.info(request, f'Новость уже в избранном')

    return redirect(request.META.get('HTTP_REFERER', 'news_list'))


@login_required
def remove_from_favorites(request, news_id):
    news = get_object_or_404(News, id=news_id)
    FavoriteNews.objects.filter(user=request.user, news=news).delete()
    messages.success(request, f'Новость удалена из избранного')

    return redirect(request.META.get('HTTP_REFERER', 'news_list'))


@login_required
def favorites_list(request):
    favorites_list = FavoriteNews.objects.filter(user=request.user).select_related('news')

    paginator = Paginator(favorites_list, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'main/favorites.html', {'page_obj': page_obj})


# ====== EMAIL-УВЕДОМЛЕНИЯ ======

def send_new_news_notification(news):
    subject = f'Новая новость: {news.title}'
    content_preview = news.content[:300] + '...' if len(news.content) > 300 else news.content

    message = f'''
Здравствуйте!

На сайте Администрации Чкаловского района опубликована новая новость:

📰 {news.title}

Краткое содержание:
{content_preview}

---
Прочитать полностью: http://127.0.0.1:8000/news/{news.id}/

Вы получили это письмо, потому что подписаны на уведомления.
Чтобы отписаться, перейдите по ссылке: http://127.0.0.1:8000/unsubscribe/

С уважением,
Администрация Чкаловского района
    '''

    recipients = EmailSubscriber.objects.filter(is_active=True).values_list('email', flat=True)

    if recipients:
        try:
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, list(recipients), fail_silently=False)
        except Exception as e:
            print(f'Ошибка отправки email: {e}')


def subscribe(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        if email:
            subscriber, created = EmailSubscriber.objects.get_or_create(email=email)
            if created:
                messages.success(request, 'Вы успешно подписались на уведомления о новых новостях!')
            else:
                if subscriber.is_active:
                    messages.info(request, 'Вы уже подписаны на уведомления.')
                else:
                    subscriber.is_active = True
                    subscriber.save()
                    messages.success(request, 'Ваша подписка восстановлена!')
        else:
            messages.error(request, 'Введите корректный email.')
    return redirect('home')


def unsubscribe(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        if email:
            try:
                subscriber = EmailSubscriber.objects.get(email=email)
                subscriber.is_active = False
                subscriber.save()
                messages.success(request, 'Вы отписались от уведомлений.')
            except EmailSubscriber.DoesNotExist:
                messages.error(request, 'Этот email не найден в базе подписчиков.')
        else:
            messages.error(request, 'Введите email для отписки.')
        return redirect('home')
    return render(request, 'main/unsubscribe.html')


# ====== УПРАВЛЕНИЕ НОВОСТЯМИ ДЛЯ АДМИНА ======

@staff_member_required
def admin_news_list(request):
    news_list = News.objects.all().order_by('-pub_date')
    return render(request, 'main/admin/news_list.html', {'news_list': news_list})


@staff_member_required
def admin_news_create(request):
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES)
        if form.is_valid():
            news = form.save(commit=False)
            news.save()
            send_new_news_notification(news)
            messages.success(request, 'Новость успешно создана! Уведомления отправлены подписчикам.')
            return redirect('admin_news_list')
    else:
        form = NewsForm()
    return render(request, 'main/admin/news_form.html', {'form': form, 'title': 'Создать новость'})


@staff_member_required
def admin_news_edit(request, news_id):
    news = get_object_or_404(News, id=news_id)
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES, instance=news)
        if form.is_valid():
            form.save()
            messages.success(request, 'Новость успешно обновлена!')
            return redirect('admin_news_list')
    else:
        form = NewsForm(instance=news)
    return render(request, 'main/admin/news_form.html', {'form': form, 'title': 'Редактировать новость'})


@staff_member_required
def admin_news_delete(request, news_id):
    news = get_object_or_404(News, id=news_id)
    if request.method == 'POST':
        news.delete()
        messages.success(request, 'Новость успешно удалена!')
        return redirect('admin_news_list')
    return render(request, 'main/admin/news_confirm_delete.html', {'news': news})


# ====== ЧАТ ПОДДЕРЖКИ ======

@login_required
def chat_list(request):
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для просмотра этой страницы.')
        return redirect('home')

    users_with_chats = User.objects.filter(chat_messages__isnull=False).distinct()

    users_data = []
    for user in users_with_chats:
        unread_count = ChatMessage.objects.filter(user=user, is_read=False, is_from_user=True).count()
        last_message = ChatMessage.objects.filter(user=user).last()
        users_data.append({
            'user': user,
            'unread_count': unread_count,
            'last_message': last_message,
            'last_message_time': last_message.created_at if last_message else None
        })

    users_data.sort(key=lambda x: x['last_message_time'] or timezone.now(), reverse=True)

    return render(request, 'main/chat_list.html', {'users_data': users_data})


@login_required
def chat_detail(request, user_id):
    """Страница чата с конкретным пользователем"""
    other_user = get_object_or_404(User, id=user_id)

    # Проверка прав
    if not request.user.is_staff and request.user != other_user:
        messages.error(request, 'У вас нет прав для просмотра этого чата.')
        return redirect('home')

    # Определяем, с кем ведётся чат
    if request.user.is_staff:
        chat_with = other_user
        # Для админа показываем ВСЕ сообщения этого пользователя
        messages_chat = ChatMessage.objects.filter(
            user=chat_with
        ).order_by('created_at')
    else:
        # Пользователь общается с админом
        admin_user = User.objects.filter(is_staff=True).first()
        chat_with = admin_user
        messages_chat = ChatMessage.objects.filter(
            user=request.user
        ).order_by('created_at')

    # Отмечаем сообщения как прочитанные (для админа)
    if request.user.is_staff:
        ChatMessage.objects.filter(user=chat_with, is_read=False, is_from_user=True).update(is_read=True)

    # Обработка отправки сообщения
    if request.method == 'POST':
        form = ChatMessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            if request.user.is_staff:
                message.user = chat_with
                message.is_from_user = False
            else:
                message.user = request.user
                message.is_from_user = True
            message.save()
            messages.success(request, 'Сообщение отправлено!')
            return redirect('chat_detail', user_id=chat_with.id if request.user.is_staff else chat_with.id)
    else:
        form = ChatMessageForm()

    context = {
        'messages': messages_chat,
        'form': form,
        'chat_user': chat_with,
        'is_admin': request.user.is_staff,
    }
    return render(request, 'main/chat_detail.html', context)


@login_required
def chat_get_messages(request, user_id):
    """AJAX-запрос для получения новых сообщений"""
    other_user = get_object_or_404(User, id=user_id)

    if not request.user.is_staff and request.user != other_user:
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)

    last_message_id = request.GET.get('last_id', 0)

    if request.user.is_staff:
        messages_chat = ChatMessage.objects.filter(
            user=other_user, id__gt=last_message_id
        ).order_by('created_at')
    else:
        admin_user = User.objects.filter(is_staff=True).first()
        messages_chat = ChatMessage.objects.filter(
            user=request.user, id__gt=last_message_id
        ).order_by('created_at')

    data = {
        'messages': [
            {
                'id': msg.id,
                'text': msg.message,
                'is_from_user': msg.is_from_user,
                'created_at': msg.created_at.strftime('%d.%m.%Y %H:%M'),
            }
            for msg in messages_chat
        ]
    }
    return JsonResponse(data)


@login_required
def chat_unread_count(request):
    if not request.user.is_staff:
        return JsonResponse({'count': 0})
    unread_count = ChatMessage.objects.filter(is_read=False, is_from_user=True).count()
    return JsonResponse({'count': unread_count})


# ====== API ДЛЯ ЧАТ-ВИДЖЕТА ======

@login_required
def chat_api_messages(request):
    messages = ChatMessage.objects.filter(user=request.user).order_by('created_at')
    data = {
        'messages': [
            {
                'id': msg.id,
                'message': msg.message,
                'is_from_user': msg.is_from_user,
                'created_at': msg.created_at.strftime('%d.%m.%Y %H:%M'),
            }
            for msg in messages
        ]
    }
    return JsonResponse(data)


@login_required
def chat_api_send(request):
    if request.method == 'POST':
        message_text = request.POST.get('message', '').strip()
        if message_text:
            admin_user = User.objects.filter(is_staff=True).first()
            message = ChatMessage.objects.create(
                user=request.user,
                message=message_text,
                is_from_user=True
            )
            return JsonResponse({'status': 'ok', 'id': message.id})
    return JsonResponse({'status': 'error'}, status=400)


@login_required
def chat_api_mark_read(request):
    ChatMessage.objects.filter(user=request.user, is_from_user=True, is_read=False).update(is_read=True)
    return JsonResponse({'status': 'ok'})


@login_required
def chat_api_unread_count(request):
    count = ChatMessage.objects.filter(user=request.user, is_from_user=False, is_read=False).count()
    return JsonResponse({'count': count})


# ====== РАЗДЕЛ "О РАЙОНЕ" ======

def about_region(request):
    """Главная страница раздела 'О районе'"""
    return render(request, 'main/about_region.html')


def about_history(request):
    """Страница 'История района'"""
    return render(request, 'main/about_history.html')


def about_institutions(request):
    """Страница 'Учреждения района'"""
    return render(request, 'main/about_institutions.html')


def about_cooperation(request):
    """Страница 'Сотрудничество'"""
    return render(request, 'main/about_cooperation.html')


def about_deputies(request):
    """Страница 'Депутаты района'"""
    return render(request, 'main/about_deputies.html')

def history_period(request, period):
    """Страница с историей за определённый период"""
    periods = {
        '1942-1945': {
            'title': '1942–1945 годы',
            'subtitle': 'Период Великой Отечественной войны',
            'data': '''
                <strong>1942 год</strong>
                <ul>
                    <li>Введен в эксплуатацию водовод от озера Карасье и технический водовод от Нижне-Исетска до «Уралхиммаша».</li>
                    <li>Распоряжением СНК СССР при заводе РТИ создан техникум резиновой промышленности.</li>
                </ul>
                <strong>1943 год</strong>
                <ul>
                    <li>Указом Президиума Верховного Совета РСФСР от 25 июня 1943 года в Свердловске образованы три новых района, в том числе Чкаловский.</li>
                    <li>Открыта первая троллейбусная линия от улицы Фрунзе до Нижне-Исетска.</li>
                    <li>Сформирован Уральский добровольческий танковый корпус.</li>
                </ul>
                <strong>1944 год</strong>
                <ul>
                    <li>Проложены трамвайные пути от остановки «Южная» до завода РТИ.</li>
                </ul>
                <strong>Сентябрь 1945 года</strong>
                <ul>
                    <li>В Чкаловский район передислоцирована Симферопольская Краснознаменная мотострелковая дивизия.</li>
                </ul>
            '''
        },
        '1946-1950': {
            'title': '1946–1950 годы',
            'subtitle': 'Послевоенное восстановление',
            'data': '''
                <strong>1946 год</strong>
                <ul><li>В поселке Химмаш создан техникум химического машиностроения.</li></ul>
                <strong>1947 год</strong>
                <ul><li>В стране отменены продовольственные карточки. Министерство утвердило техплан строительства нового завода РТИ.</li></ul>
                <strong>1949 год</strong>
                <ul><li>Построена котельная завода РТИ.</li></ul>
                <strong>1950 год</strong>
                <ul><li>Началось строительство крупнейшего в стране завода резиновых технических изделий.</li></ul>
            '''
        },
        '1951-1999': {
            'title': '1951–1999 годы',
            'subtitle': 'Развитие и реконструкция',
            'data': '''
                <strong>1951 год</strong> — Пущена первая очередь Елизаветинского кирпичного завода.<br>
                <strong>1953 год</strong> — Открыта троллейбусная линия от Нижне-Исетска до Химмаша.<br>
                <strong>1954 год</strong> — Первая музыкальная школа в поселке Химмаш.<br>
                <strong>1958 год</strong> — Создан НИИ горного машиностроения.<br>
                <strong>1959 год</strong> — Горнощитский сельсовет перечислен в подчинение Чкаловского района.<br>
                <strong>1971 год</strong> — Свердловский завод РТИ награжден орденом Трудового Красного Знамени.<br>
                <strong>1992 год</strong> — Прекращены полномочия Исполкома, правопреемником стала администрация района.<br>
                <strong>1993 год</strong> — 50-летие района.
            '''
        },
        '2000-2025': {
            'title': '2000–2025 годы',
            'subtitle': 'Современный период',
            'data': '''
                <strong>2000 год</strong> — За 1996-2000 годы введено 349,3 тыс. кв. м жилья.<br>
                <strong>2001 год</strong> — Численность населения — 219,1 тыс. человек.<br>
                <strong>2005 год</strong> — Чкаловский район признан самым благоустроенным в Екатеринбурге.<br>
                <strong>2006 год</strong> — Открыт аквапарк «Лимпопо».<br>
                <strong>2011 год</strong> — Открыта станция метро «Ботаническая».<br>
                <strong>2012 год</strong> — Открыта станция метро «Чкаловская».<br>
                <strong>2013 год</strong> — 70-летний юбилей района.<br>
                <strong>2020 год</strong> — Открыта школа № 215 «Созвездие».<br>
                <strong>2024 год</strong> — Введена школа № 300 «Перспектива».<br>
                <strong>2025 год</strong> — 80-летие Победы.
            '''
        }
    }

    period_data = periods.get(period, None)
    if not period_data:
        return redirect('about_history')

    return render(request, 'main/history_period.html', {'period': period_data, 'period_slug': period})


# ====== УЧРЕЖДЕНИЯ РАЙОНА ======

def institutions_category(request, slug):
    """Страница с учреждениями определённой категории"""
    from .models import InstitutionCategory
    category = get_object_or_404(InstitutionCategory, slug=slug)
    institutions = category.institutions.all().order_by('order', 'name')
    return render(request, 'main/institutions_category.html', {
        'category': category,
        'institutions': institutions
    })

def institutions(request):
    """Главная страница раздела 'Учреждения района'"""
    from .models import InstitutionCategory
    categories = InstitutionCategory.objects.all()
    return render(request, 'main/about_institutions.html', {'categories': categories})