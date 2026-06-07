from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import user_passes_test
from functools import wraps
from .models import ServiceRequest


def staff_required(view_func):
    """Декоратор для проверки, что пользователь является сотрудником"""

    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied("Доступ только для сотрудников")
        return view_func(request, *args, **kwargs)

    return _wrapped_view


def can_view_request(view_func):
    """Декоратор для проверки прав на просмотр заявки"""

    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        request_id = kwargs.get('pk')
        try:
            service_request = ServiceRequest.objects.get(pk=request_id)
            if not service_request.can_user_view(request.user):
                raise PermissionDenied("У вас нет прав для просмотра этой заявки")
        except ServiceRequest.DoesNotExist:
            raise PermissionDenied("Заявка не найдена")

        return view_func(request, *args, **kwargs)

    return _wrapped_view


def can_edit_request(view_func):
    """Декоратор для проверки прав на редактирование заявки"""

    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        request_id = kwargs.get('pk')
        try:
            service_request = ServiceRequest.objects.get(pk=request_id)
            if not service_request.can_user_edit(request.user):
                raise PermissionDenied("У вас нет прав для редактирования этой заявки")
        except ServiceRequest.DoesNotExist:
            raise PermissionDenied("Заявка не найдена")

        return view_func(request, *args, **kwargs)

    return _wrapped_view