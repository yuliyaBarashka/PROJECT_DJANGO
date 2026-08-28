"""
Утилиты для отправки рассылок
"""

from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from django.conf import settings
import logging
from .models import MailingAttempt

logger = logging.getLogger(__name__)


def send_mailing(mailing_id):
    """
    Отправка рассылки получателям с созданием попыток
    
    Args:
        mailing_id: ID рассылки
        
    Returns:
        tuple: (success: bool, message: str)
    """
    from .models import Mailing, MailingAttempt
    
    try:
        mailing = Mailing.objects.select_related('message', 'user').prefetch_related('recipients').get(id=mailing_id)
    except Mailing.DoesNotExist:
        logger.error(f'Рассылка #{mailing_id} не найдена')
        return False, 'Рассылка не найдена'

    # Проверка разрешения на отправку
    allowed, message = mailing.is_send_allowed()
    if not allowed:
        logger.warning(f'Отправка рассылки #{mailing_id} запрещена: {message}')
        return False, message

    recipients = mailing.recipients.all()
    if not recipients.exists():
        return False, 'Нет получателей для рассылки'

    attempts_data = []
    success_count = 0
    failed_count = 0

    for recipient in recipients:
        try:
            # Отправка письма
            result = send_mail(
                subject=mailing.message.subject,
                message=mailing.message.body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient.email],
                fail_silently=False,
            )
            
            if result:
                status = MailingAttempt.Status.SUCCESS
                response = 'Письмо отправлено успешно'
                success_count += 1
            else:
                status = MailingAttempt.Status.FAILED
                response = 'Ошибка отправки'
                failed_count += 1

        except Exception as e:
            status = MailingAttempt.Status.FAILED
            response = str(e)
            failed_count += 1
            logger.error(f'Ошибка отправки письма получателю {recipient.email}: {e}')

        attempts_data.append({
            'mailing': mailing,
            'recipient': recipient,
            'status': status,
            'server_response': response,
            'attempt_time': timezone.now()
        })

    # Создание записей о попытках с использованием batch
    if attempts_data:
        with transaction.atomic():
            MailingAttempt.objects.bulk_create([
                MailingAttempt(**data) for data in attempts_data
            ])

    # Обновление статуса рассылки
    mailing.update_status()

    logger.info(f'Рассылка #{mailing_id} завершена. Успешно: {success_count}, Ошибок: {failed_count}')
    
    return True, f'Отправлено успешно: {success_count}, Ошибок: {failed_count}'


def get_mailing_statistics(mailing_id):
    """
    Получение статистики по рассылке
    
    Args:
        mailing_id: ID рассылки
        
    Returns:
        dict: Статистика
    """
    from .models import MailingAttempt
    
    attempts = MailingAttempt.objects.filter(mailing_id=mailing_id)
    total = attempts.count()
    success = attempts.filter(status=MailingAttempt.Status.SUCCESS).count()
    failed = attempts.filter(status=MailingAttempt.Status.FAILED).count()
    
    return {
        'total': total,
        'success': success,
        'failed': failed,
        'success_rate': (success / total * 100) if total > 0 else 0
    }
