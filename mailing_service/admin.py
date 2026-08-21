from django.contrib import admin
from django.contrib.admin import AdminSite
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import User, Group
from django.contrib.auth.admin import UserAdmin, GroupAdmin


class CustomAdminSite(AdminSite):
    """Кастомная админ-панель"""
    site_header = 'Управление сервисом рассылок'
    site_title = 'Администрирование'
    index_title = 'Панель управления'
    site_url = '/'
    
    def get_app_list(self, request):
        """Переопределение списка приложений для лучшей группировки"""
        app_list = super().get_app_list(request)
        
        # Группировка приложений
        for app in app_list:
            if app['app_label'] == 'auth':
                app['name'] = 'Пользователи и права'
            elif app['app_label'] == 'mailing':
                app['name'] = 'Рассылки'
        
        return app_list


# Создаем экземпляр кастомной админки
admin_site = CustomAdminSite(name='custom_admin')

# Регистрируем модели
from mailing.models import Recipient, Message, Mailing, MailingAttempt
from mailing.admin import RecipientAdmin, MessageAdmin, MailingAdmin, MailingAttemptAdmin

admin_site.register(Recipient, RecipientAdmin)
admin_site.register(Message, MessageAdmin)
admin_site.register(Mailing, MailingAdmin)
admin_site.register(MailingAttempt, MailingAttemptAdmin)
admin_site.register(User, UserAdmin)
admin_site.register(Group, GroupAdmin)
