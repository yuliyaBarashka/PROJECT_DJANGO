from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView, View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.core.cache import cache
from django.db.models import Count, Q
from django.utils import timezone
from django.contrib.auth import get_user_model
from .models import Recipient, Message, Mailing, MailingAttempt

User = get_user_model()


class HomeView(LoginRequiredMixin, TemplateView):
    template_name = 'mailing/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        cache_key = f'home_stats_{self.request.user.id}'
        stats = cache.get(cache_key)
        
        if stats is None:
            if self.request.user.is_staff:
                mailings = Mailing.objects.all()
                recipients = Recipient.objects.all()
            else:
                mailings = Mailing.objects.filter(user=self.request.user)
                recipients = Recipient.objects.filter(user=self.request.user)
            
            now = timezone.now()
            
            stats = {
                'total_mailings': mailings.count(),
                'active_mailings': mailings.filter(
                    start_time__lte=now,
                    end_time__gte=now,
                    status=Mailing.Status.STARTED
                ).count(),
                'total_recipients': recipients.count(),
                'successful_attempts': MailingAttempt.objects.filter(
                    mailing__in=mailings,
                    status=MailingAttempt.Status.SUCCESS
                ).count(),
                'failed_attempts': MailingAttempt.objects.filter(
                    mailing__in=mailings,
                    status=MailingAttempt.Status.FAILED
                ).count(),
            }
            cache.set(cache_key, stats, timeout=300)
        
        context['stats'] = stats
        return context


class RecipientListView(LoginRequiredMixin, ListView):
    model = Recipient
    template_name = 'mailing/recipient_list.html'
    context_object_name = 'recipients'
    paginate_by = 10
    
    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff:
            qs = qs.filter(user=self.request.user)
        return qs


class RecipientCreateView(LoginRequiredMixin, CreateView):
    model = Recipient
    fields = ['email', 'full_name', 'comment']
    template_name = 'mailing/recipient_form.html'
    success_url = reverse_lazy('mailing:recipient_list')
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Получатель успешно добавлен')
        return super().form_valid(form)


class RecipientUpdateView(LoginRequiredMixin, UpdateView):
    model = Recipient
    fields = ['email', 'full_name', 'comment']
    template_name = 'mailing/recipient_form.html'
    success_url = reverse_lazy('mailing:recipient_list')
    
    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff:
            qs = qs.filter(user=self.request.user)
        return qs
    
    def form_valid(self, form):
        messages.success(self.request, 'Данные получателя обновлены')
        return super().form_valid(form)


class RecipientDeleteView(LoginRequiredMixin, DeleteView):
    model = Recipient
    template_name = 'mailing/recipient_confirm_delete.html'
    success_url = reverse_lazy('mailing:recipient_list')
    
    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff:
            qs = qs.filter(user=self.request.user)
        return qs


class MessageListView(LoginRequiredMixin, ListView):
    model = Message
    template_name = 'mailing/message_list.html'
    context_object_name = 'messages'
    paginate_by = 10
    
    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff:
            qs = qs.filter(user=self.request.user)
        return qs


class MessageCreateView(LoginRequiredMixin, CreateView):
    model = Message
    fields = ['subject', 'body']
    template_name = 'mailing/message_form.html'
    success_url = reverse_lazy('mailing:message_list')
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Сообщение успешно создано')
        return super().form_valid(form)


class MessageUpdateView(LoginRequiredMixin, UpdateView):
    model = Message
    fields = ['subject', 'body']
    template_name = 'mailing/message_form.html'
    success_url = reverse_lazy('mailing:message_list')
    
    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff:
            qs = qs.filter(user=self.request.user)
        return qs


class MessageDeleteView(LoginRequiredMixin, DeleteView):
    model = Message
    template_name = 'mailing/message_confirm_delete.html'
    success_url = reverse_lazy('mailing:message_list')
    
    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff:
            qs = qs.filter(user=self.request.user)
        return qs


class MailingListView(LoginRequiredMixin, ListView):
    model = Mailing
    template_name = 'mailing/mailing_list.html'
    context_object_name = 'mailings'
    paginate_by = 10
    
    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff:
            qs = qs.filter(user=self.request.user)
        return qs.select_related('message', 'user').prefetch_related('recipients')


class MailingDetailView(LoginRequiredMixin, DetailView):
    model = Mailing
    template_name = 'mailing/mailing_detail.html'
    context_object_name = 'mailing'
    
    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        obj.update_status()
        return obj


class MailingCreateView(LoginRequiredMixin, CreateView):
    model = Mailing
    fields = ['start_time', 'end_time', 'message', 'recipients']
    template_name = 'mailing/mailing_form.html'
    success_url = reverse_lazy('mailing:mailing_list')
    
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['message'].queryset = Message.objects.filter(user=self.request.user)
        form.fields['recipients'].queryset = Recipient.objects.filter(user=self.request.user)
        return form
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Рассылка успешно создана')
        return super().form_valid(form)


class MailingUpdateView(LoginRequiredMixin, UpdateView):
    model = Mailing
    fields = ['start_time', 'end_time', 'message', 'recipients']
    template_name = 'mailing/mailing_form.html'
    success_url = reverse_lazy('mailing:mailing_list')
    
    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff:
            qs = qs.filter(user=self.request.user)
        return qs
    
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['message'].queryset = Message.objects.filter(user=self.request.user)
        form.fields['recipients'].queryset = Recipient.objects.filter(user=self.request.user)
        return form


class MailingDeleteView(LoginRequiredMixin, DeleteView):
    model = Mailing
    template_name = 'mailing/mailing_confirm_delete.html'
    success_url = reverse_lazy('mailing:mailing_list')
    
    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff:
            qs = qs.filter(user=self.request.user)
        return qs


class MailingSendView(LoginRequiredMixin, View):
    def post(self, request, pk):
        mailing = get_object_or_404(Mailing, pk=pk)
        messages.success(request, f'Рассылка #{pk} отправлена!')
        return redirect('mailing:mailing_detail', pk=pk)


class ManagerUserListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = User
    template_name = 'mailing/manager/user_list.html'
    context_object_name = 'users'
    paginate_by = 20
    
    def test_func(self):
        return self.request.user.is_staff


class ManagerUserBlockView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.is_staff
    
    def post(self, request, user_id):
        user = get_object_or_404(User, pk=user_id)
        if user == request.user:
            messages.error(request, 'Вы не можете заблокировать себя')
        else:
            user.is_active = not user.is_active
            user.save()
            status = 'заблокирован' if not user.is_active else 'разблокирован'
            messages.success(request, f'Пользователь {user.username} {status}')
        return redirect('mailing:manager_users')


class ManagerMailingListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Mailing
    template_name = 'mailing/manager/mailing_list.html'
    context_object_name = 'mailings'
    paginate_by = 20
    
    def test_func(self):
        return self.request.user.is_staff
    
    def get_queryset(self):
        return super().get_queryset().select_related('message', 'user').prefetch_related('recipients')


class ManagerMailingToggleView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.is_staff
    
    def post(self, request, mailing_id):
        mailing = get_object_or_404(Mailing, pk=mailing_id)
        mailing.is_active = not mailing.is_active
        mailing.save()
        status = 'активирована' if mailing.is_active else 'отключена'
        messages.success(request, f'Рассылка #{mailing.id} {status}')
        return redirect('mailing:manager_mailings')


class MailingSendView(LoginRequiredMixin, View):
    """
    Контроллер для отправки рассылки
    """
    def post(self, request, pk):
        mailing = get_object_or_404(Mailing, pk=pk)
        
        # Проверка прав
        if not request.user.is_staff and mailing.user != request.user:
            messages.error(request, 'У вас нет прав на отправку этой рассылки')
            return redirect('mailing:mailing_detail', pk=pk)
        
        # Проверка разрешения на отправку
        allowed, message = mailing.is_send_allowed()
        if not allowed:
            messages.error(request, f'Ошибка: {message}')
            return redirect('mailing:mailing_detail', pk=pk)
        
        # Отправка рассылки
        success, result = send_mailing(pk)
        
        if success:
            messages.success(request, f'Рассылка отправлена: {result}')
        else:
            messages.error(request, f'Ошибка отправки: {result}')
        
        return redirect('mailing:mailing_detail', pk=pk)
