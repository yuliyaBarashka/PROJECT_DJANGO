from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from .models import Recipient, Message, Mailing, MailingAttempt


@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    """Администрирование получателей"""
    list_display = ['id', 'full_name', 'email', 'user', 'created_at', 'mailings_count']
    list_filter = ['user', 'created_at', 'updated_at']
    search_fields = ['email', 'full_name', 'comment']
    readonly_fields = ['created_at', 'updated_at']
    list_display_links = ['id', 'full_name']
    list_per_page = 25
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('full_name', 'email', 'comment')
        }),
        ('Владелец', {
            'fields': ('user',)
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def mailings_count(self, obj):
        """Количество рассылок получателя"""
        count = obj.mailings.count()
        if count > 0:
            url = reverse('admin:mailing_mailing_changelist') + f'?recipients__id__exact={obj.id}'
            return format_html('<a href="{}">{}</a>', url, count)
        return count
    mailings_count.short_description = 'Рассылок'
    
    actions = ['delete_selected']
    
    def get_queryset(self, request):
        """Оптимизация запросов"""
        return super().get_queryset(request).select_related('user').prefetch_related('mailings')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    """Администрирование сообщений"""
    list_display = ['id', 'subject', 'user', 'created_at', 'mailings_count']
    list_filter = ['user', 'created_at', 'updated_at']
    search_fields = ['subject', 'body']
    readonly_fields = ['created_at', 'updated_at']
    list_display_links = ['id', 'subject']
    list_per_page = 25
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Содержание', {
            'fields': ('subject', 'body')
        }),
        ('Владелец', {
            'fields': ('user',)
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def mailings_count(self, obj):
        """Количество рассылок с этим сообщением"""
        count = obj.mailings.count()
        if count > 0:
            url = reverse('admin:mailing_mailing_changelist') + f'?message__id__exact={obj.id}'
            return format_html('<a href="{}">{}</a>', url, count)
        return count
    mailings_count.short_description = 'Рассылок'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user').prefetch_related('mailings')


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    """Администрирование рассылок"""
    list_display = [
        'id', 'message_subject', 'user', 'status_badge', 
        'start_time', 'end_time', 'is_active_badge', 'recipients_count'
    ]
    list_filter = ['status', 'is_active', 'user', 'start_time', 'end_time']
    search_fields = ['message__subject', 'message__body', 'user__username']
    readonly_fields = ['created_at', 'updated_at', 'status']
    list_display_links = ['id', 'message_subject']
    list_per_page = 25
    date_hierarchy = 'start_time'
    filter_horizontal = ['recipients']
    
    fieldsets = (
        ('Временные параметры', {
            'fields': ('start_time', 'end_time')
        }),
        ('Содержание', {
            'fields': ('message', 'recipients')
        }),
        ('Статус', {
            'fields': ('status', 'is_active')
        }),
        ('Владелец', {
            'fields': ('user',)
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def message_subject(self, obj):
        """Тема сообщения с ссылкой"""
        url = reverse('admin:mailing_message_change', args=[obj.message.id])
        return format_html('<a href="{}">{}</a>', url, obj.message.subject)
    message_subject.short_description = 'Сообщение'
    
    def status_badge(self, obj):
        """Статус в виде цветного бейджа"""
        colors = {
            'Создана': 'blue',
            'Запущена': 'green',
            'Завершена': 'gray',
            'Приостановлена': 'orange',
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 12px; font-size: 12px;">{}</span>',
            color,
            obj.status
        )
    status_badge.short_description = 'Статус'
    
    def is_active_badge(self, obj):
        """Активность в виде цветного бейджа"""
        if obj.is_active:
            return format_html(
                '<span style="background-color: #28a745; color: white; padding: 3px 10px; border-radius: 12px; font-size: 12px;">✓ Активна</span>'
            )
        return format_html(
            '<span style="background-color: #dc3545; color: white; padding: 3px 10px; border-radius: 12px; font-size: 12px;">✗ Отключена</span>'
        )
    is_active_badge.short_description = 'Активна'
    
    def recipients_count(self, obj):
        """Количество получателей"""
        count = obj.recipients.count()
        if count > 0:
            return format_html('<span style="font-weight: bold;">{}</span>', count)
        return count
    recipients_count.short_description = 'Получателей'
    
    actions = ['send_selected_mailings']
    
    def send_selected_mailings(self, request, queryset):
        """Действие для отправки выбранных рассылок"""
        count = queryset.count()
        self.message_user(request, f'Отправка {count} рассылок запущена (демо)')
    send_selected_mailings.short_description = 'Отправить выбранные рассылки'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('message', 'user').prefetch_related('recipients')
    
    def save_model(self, request, obj, form, change):
        if not change:  # Создание нового объекта
            obj.user = request.user
        super().save_model(request, obj, form, change)
    
    def get_readonly_fields(self, request, obj=None):
        """Запрет редактирования статуса и владельца"""
        readonly = list(self.readonly_fields)
        if obj:  # При редактировании
            readonly.extend(['user'])
        return readonly


@admin.register(MailingAttempt)
class MailingAttemptAdmin(admin.ModelAdmin):
    """Администрирование попыток отправки"""
    list_display = ['id', 'mailing_id', 'recipient_email', 'status_badge', 'attempt_time']
    list_filter = ['status', 'attempt_time']
    search_fields = ['mailing__message__subject', 'recipient__email', 'server_response']
    readonly_fields = ['attempt_time', 'status', 'server_response']
    list_per_page = 50
    date_hierarchy = 'attempt_time'
    
    fieldsets = (
        ('Информация о попытке', {
            'fields': ('mailing', 'recipient', 'status', 'server_response')
        }),
        ('Дата', {
            'fields': ('attempt_time',)
        }),
    )
    
    def recipient_email(self, obj):
        """Email получателя с ссылкой"""
        url = reverse('admin:mailing_recipient_change', args=[obj.recipient.id])
        return format_html('<a href="{}">{}</a>', url, obj.recipient.email)
    recipient_email.short_description = 'Получатель'
    
    def mailing_id(self, obj):
        """ID рассылки с ссылкой"""
        url = reverse('admin:mailing_mailing_change', args=[obj.mailing.id])
        return format_html('<a href="{}">#{}</a>', url, obj.mailing.id)
    mailing_id.short_description = 'Рассылка'
    
    def status_badge(self, obj):
        """Статус в виде цветного бейджа"""
        if obj.status == 'Успешно':
            return format_html(
                '<span style="background-color: #28a745; color: white; padding: 3px 10px; border-radius: 12px; font-size: 12px;">✓ Успешно</span>'
            )
        return format_html(
            '<span style="background-color: #dc3545; color: white; padding: 3px 10px; border-radius: 12px; font-size: 12px;">✗ Ошибка</span>'
        )
    status_badge.short_description = 'Статус'
    
    def has_add_permission(self, request):
        """Запрет на добавление через админку"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Запрет на изменение через админку"""
        return False
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('mailing', 'recipient', 'mailing__message')
