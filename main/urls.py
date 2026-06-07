from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # ====== СИСТЕМА ЗАЯВОК НА УСЛУГИ ======
    path('service-requests/', views.service_request_list, name='service_request_list'),
    path('service-requests/create/', views.service_request_create, name='create_service_request'),
    path('service-requests/<int:pk>/', views.service_request_detail, name='service_request_detail'),
    path('service-requests/<int:pk>/update/', views.service_request_update, name='service_request_update'),
    path('service-requests/<int:pk>/delete/', views.service_request_delete, name='service_request_delete'),
    path('service-requests/admin/dashboard/', views.service_request_admin_dashboard,
         name='service_request_admin_dashboard'),

    # ====== ОСНОВНЫЕ СТРАНИЦЫ ======
    path('', views.home, name='home'),
    path('news/', views.news_list, name='news_list'),
    path('news/<int:news_id>/', views.news_detail, name='news_detail'),
    path('services/', views.services, name='services'),
    path('appeals/create/', views.create_appeal, name='create_appeal'),
    path('appeals/my/', views.my_appeals, name='my_appeals'),
    path('documents/', views.documents, name='documents'),
    path('departments/', views.departments, name='departments'),
    path('map/', views.map_page, name='map'),
    path('contact/', views.contact, name='contact'),

    # ====== АВТОРИЗАЦИЯ И ПРОФИЛЬ ======
    path('login/', auth_views.LoginView.as_view(template_name='users/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),

    # ====== ИЗБРАННЫЕ НОВОСТИ ======
    path('news/favorites/', views.favorites_list, name='favorites_list'),
    path('news/favorites/add/<int:news_id>/', views.add_to_favorites, name='add_to_favorites'),
    path('news/favorites/remove/<int:news_id>/', views.remove_from_favorites, name='remove_from_favorites'),

    # ====== УПРАВЛЕНИЕ НОВОСТЯМИ ДЛЯ АДМИНА ======
    path('manage/news/', views.admin_news_list, name='admin_news_list'),
    path('manage/news/create/', views.admin_news_create, name='admin_news_create'),
    path('manage/news/<int:news_id>/edit/', views.admin_news_edit, name='admin_news_edit'),
    path('manage/news/<int:news_id>/delete/', views.admin_news_delete, name='admin_news_delete'),

    # ====== EMAIL-УВЕДОМЛЕНИЯ (ПОДПИСКА / ОТПИСКА) ======
    path('subscribe/', views.subscribe, name='subscribe'),
    path('unsubscribe/', views.unsubscribe, name='unsubscribe'),

    # ====== ЧАТ ПОДДЕРЖКИ ======
    path('chat/', views.chat_list, name='chat_list'),
    path('chat/<int:user_id>/', views.chat_detail, name='chat_detail'),
    path('chat/get_messages/<int:user_id>/', views.chat_get_messages, name='chat_get_messages'),
    path('chat/unread_count/', views.chat_unread_count, name='chat_unread_count'),

    # ====== API ДЛЯ ЧАТ-ВИДЖЕТА ======
    path('chat/api/messages/', views.chat_api_messages, name='chat_api_messages'),
    path('chat/api/send/', views.chat_api_send, name='chat_api_send'),
    path('chat/api/mark_read/', views.chat_api_mark_read, name='chat_api_mark_read'),
    path('chat/api/unread_count/', views.chat_api_unread_count, name='chat_api_unread_count'),

    # ====== РАЗДЕЛ "О РАЙОНЕ" ======
    path('about/', views.about_region, name='about_region'),
    path('about/history/', views.about_history, name='about_history'),
    path('about/cooperation/', views.about_cooperation, name='about_cooperation'),
    path('about/deputies/', views.about_deputies, name='about_deputies'),

    # ====== ИСТОРИЯ РАЙОНА (ПЕРИОДЫ) ======
    path('history/<str:period>/', views.history_period, name='history_period'),

    # ====== УЧРЕЖДЕНИЯ РАЙОНА ======
    path('about/institutions/', views.institutions, name='about_institutions'),
    path('about/institutions/<slug:slug>/', views.institutions_category, name='institutions_category'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)