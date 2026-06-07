from django.contrib import admin
from django.utils.html import format_html
from .models import Category, News, Appeal, ServiceRequest, InstitutionCategory, Institution


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    """Административный интерфейс для заявок на услуги"""

    list_display = ['id', 'full_name', 'service_category', 'subtype_display', 'status', 'created_at', 'admin_actions']
    list_filter = ['status', 'service_category', 'created_at', 'is_archived']
    search_fields = ['full_name', 'address', 'phone', 'email', 'description', 'user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at', 'display_subtype']
    date_hierarchy = 'created_at'
    actions = ['mark_as_completed', 'mark_as_in_progress', 'mark_as_pending', 'archive_requests', 'unarchive_requests']

    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'full_name', 'phone', 'email', 'address')
        }),
        ('Информация об услуге', {
            'fields': ('service_category', 'display_subtype', 'description')
        }),
        ('Дополнительные данные', {
            'fields': ('certificate_purpose', 'housing_square', 'family_members',
                       'land_area', 'cadastral_number', 'monthly_income', 'special_category'),
            'classes': ('collapse',)
        }),
        ('Документы', {
            'fields': ('document1', 'document2', 'document3'),
            'classes': ('collapse',)
        }),
        ('Статус и управление', {
            'fields': ('status', 'assigned_to', 'admin_notes', 'is_archived')
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def subtype_display(self, obj):
        """Отображение подтипа в читаемом формате"""
        return obj.get_subtype_display()

    subtype_display.short_description = 'Тип услуги'

    def display_subtype(self, obj):
        """Только для чтения в форме редактирования"""
        return obj.get_subtype_display()

    display_subtype.short_description = 'Тип услуги (только чтение)'

    def admin_actions(self, obj):
        """Кнопки действий в списке"""
        return format_html(
            '<div class="admin-actions">'
            '<a href="/admin/main/servicerequest/{}/change/" class="button" style="margin-right:5px;">✏️</a>'
            '<a href="/admin/main/servicerequest/{}/delete/" class="button" style="color:#dc3545;">🗑️</a>'
            '</div>',
            obj.id, obj.id
        )

    admin_actions.short_description = 'Действия'
    admin_actions.allow_tags = True

    def mark_as_completed(self, request, queryset):
        updated = queryset.update(status='completed')
        self.message_user(request, f'{updated} заявок отмечены как выполненные')

    mark_as_completed.short_description = "✅ Отметить как выполненные"

    def mark_as_in_progress(self, request, queryset):
        updated = queryset.update(status='in_progress')
        self.message_user(request, f'{updated} заявок отмечены как в работе')

    mark_as_in_progress.short_description = "⚙️ Отметить как в работе"

    def mark_as_pending(self, request, queryset):
        updated = queryset.update(status='pending')
        self.message_user(request, f'{updated} заявок отмечены как в обработке')

    mark_as_pending.short_description = "⏳ Отметить как в обработке"

    def archive_requests(self, request, queryset):
        updated = queryset.update(is_archived=True)
        self.message_user(request, f'{updated} заявок перемещены в архив')

    archive_requests.short_description = "📁 Переместить в архив"

    def unarchive_requests(self, request, queryset):
        updated = queryset.update(is_archived=False)
        self.message_user(request, f'{updated} заявок извлечены из архива')

    unarchive_requests.short_description = "📂 Извлечь из архива"

    def get_queryset(self, request):
        """Оптимизация запросов"""
        queryset = super().get_queryset(request)
        return queryset.select_related('user', 'assigned_to')

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Фильтрация пользователей для поля assigned_to"""
        if db_field.name == "assigned_to":
            kwargs["queryset"] = db_field.related_model.objects.filter(is_staff=True)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    class Media:
        css = {
            'all': ('admin/css/custom.css',)
        }


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']
    search_fields = ['name']
    list_display_links = ['name']


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'category', 'pub_date', 'has_image']
    list_filter = ['category', 'pub_date']
    search_fields = ['title', 'content']
    date_hierarchy = 'pub_date'
    readonly_fields = ['pub_date']

    def has_image(self, obj):
        return "✅" if obj.image else "❌"

    has_image.short_description = 'Изображение'


@admin.register(Appeal)
class AppealAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'title', 'status', 'created_at', 'is_recent']
    list_filter = ['status', 'created_at']
    search_fields = ['title', 'text', 'user__username', 'user__email']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'

    def is_recent(self, obj):
        from django.utils import timezone
        from datetime import timedelta
        if obj.created_at > timezone.now() - timedelta(days=1):
            return "🆕"
        return ""

    is_recent.short_description = 'Новое'


# ====== УПРАВЛЕНИЕ УЧРЕЖДЕНИЯМИ РАЙОНА ======

@admin.register(InstitutionCategory)
class InstitutionCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('order',)


@admin.register(Institution)
class InstitutionAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'phone', 'website', 'vk_url', 'order')
    list_filter = ('category',)
    search_fields = ('name', 'address', 'phone', 'email')
    list_editable = ('order',)