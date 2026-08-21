from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


class CustomUserAdmin(UserAdmin):
    """Расширенная админка для пользователей"""
    list_display = [
        'username', 'email', 'first_name', 'last_name', 
        'is_staff', 'is_active', 'date_joined_display', 
        'mailings_count_display', 'recipients_count_display'
    ]
    list_filter = ['is_staff', 'is_active', 'date_joined', 'groups']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    list_display_links = ['username', 'email']
    list_per_page = 25
    date_hierarchy = 'date_joined'
    
    # Исправляем fieldsets - убираем дублирующиеся поля
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'email')}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    
    def date_joined_display(self, obj):
        """Дата регистрации в формате"""
        return obj.date_joined.strftime('%d.%m.%Y %H:%M')
    date_joined_display.short_description = 'Зарегистрирован'
    
    def mailings_count_display(self, obj):
        """Количество рассылок пользователя"""
        count = obj.mailings.count()
        if count > 0:
            url = reverse('admin:mailing_mailing_changelist') + f'?user__id__exact={obj.id}'
            return format_html('<a href="{}" style="font-weight: bold;">{}</a>', url, count)
        return count
    mailings_count_display.short_description = 'Рассылок'
    
    def recipients_count_display(self, obj):
        """Количество получателей пользователя"""
        count = obj.recipients.count()
        if count > 0:
            url = reverse('admin:mailing_recipient_changelist') + f'?user__id__exact={obj.id}'
            return format_html('<a href="{}" style="font-weight: bold;">{}</a>', url, count)
        return count
    recipients_count_display.short_description = 'Получателей'
    
    actions = ['block_users', 'unblock_users']
    
    def block_users(self, request, queryset):
        """Заблокировать пользователей"""
        count = queryset.update(is_active=False)
        self.message_user(request, f'Заблокировано {count} пользователей')
    block_users.short_description = 'Заблокировать выбранных пользователей'
    
    def unblock_users(self, request, queryset):
        """Разблокировать пользователей"""
        count = queryset.update(is_active=True)
        self.message_user(request, f'Разблокировано {count} пользователей')
    unblock_users.short_description = 'Разблокировать выбранных пользователей'
    
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('mailings', 'recipients')


# Перерегистрируем модель User
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
