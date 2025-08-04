from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, get_object_or_404
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from email_service.forms import MailingManagerForm, MailingForm, MessageForm, ClientForm
from email_service.models import Mailing_Client, Mailing_Message, Mailing, Last_Mailing_Attempt
from email_service.services import get_cached_articles


class ClientListView(ListView):
    model = Mailing_Client
    template_name = "email_service/client_list.html"
    context_object_name = "client_list"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        for product in context["client_list"]:
            product.active_version = product.versions.filter(is_current=True).first()
        return context


class MainPage(View):
    """statistics"""
    def get(self, request, *args, **kwargs):
        total_mailings = Mailing.objects.count()
        active_mailings = Mailing.objects.filter(status="started").count()
        unique_clients_count = Mailing_Client.objects.distinct().count()

        random_articles = get_cached_articles()

        context = {
            "total_mailings": total_mailings,
            "active_mailings": active_mailings,
            "unique_clients_count": unique_clients_count,
            "random_articles": random_articles,
        }

        return render(request, "mailing/index.html", context)

class ClientDetailView(DetailView):
    model = Mailing_Client
    template_name = "mailing/client_detail.html"


class ClientCreateView(LoginRequiredMixin, CreateView):
    model = Mailing_Client
    form_class = ClientForm
    success_url = reverse_lazy("mailing:client_list")

    def form_valid(self, form):
        """ function to create client only for authorised user """
        client = form.save()
        user = self.request.user
        client.owner = user
        client.save()
        return super().form_valid(form)


class ClientUpdateView(UpdateView):
    model = Mailing_Client
    form_class = ClientForm
    success_url = reverse_lazy("mailing:client_list")


class ClientDeleteView(DeleteView):
    model = Mailing_Client
    template_name = "mailing/client_confirm_delete.html"
    success_url = reverse_lazy("mailing:client_list")


""" CRUD for message"""
class MessageListView(ListView):
    model = Mailing_Message
    template_name = "mailing/message_list.html"
    context_object_name = "messages"

    def get_queryset(self):
        if self.request.user.is_authenticated:
            if self.request.user.is_superuser:
                """ show all messages for admin """
                return Mailing_Message.objects.all()
            else:
                """ show messages related to the user"""
                return Mailing_Message.objects.filter(owner=self.request.user)
        else:
            """ show all messages """
            return Mailing_Message.objects.all()


class MessageDetailView(DetailView):
    model = Mailing_Message
    template_name = "mailing/message_detail.html"


class MessageCreateView(LoginRequiredMixin, CreateView):
    model = Mailing_Message
    form_class = MessageForm
    success_url = reverse_lazy("mailing:message_list")

    def form_valid(self, form):
        """only authorised used creates messages"""
        message = form.save()
        user = self.request.user
        message.owner = user
        message.save()
        return super().form_valid(form)


class MessageUpdateView(UpdateView):
    model = Mailing_Message
    form_class = MessageForm
    success_url = reverse_lazy("mailing:message_list")


class MessageDeleteView(DeleteView):
    model = Mailing_Message
    template_name = "mailing/message_confirm_delete.html"
    success_url = reverse_lazy("mailing:message_list")


""" CRUD for messaging"""
class MailingListView(ListView):
    model = Mailing
    template_name = "mailing/mailing_list.html"
    context_object_name = "mailings"

    def get_queryset(self):
        if self.request.user.is_authenticated:
            if self.request.user.is_superuser or self.request.user.groups.filter(name='managers').exists():
                # Если пользователь администратор или менеджер, показать все рассылки
                return Mailing.objects.all()
            else:
                # Иначе показать рассылки, связанные с текущим пользователем
                return Mailing.objects.filter(owner=self.request.user)
        else:
            # Если пользователь не аутентифицирован, показать все рассылки
            return Mailing.objects.all()


class MailingDetailView(DetailView):
    model = Mailing
    template_name = "mailing/mailing_detail.html"


class MailingCreateView(LoginRequiredMixin, CreateView):
    model = Mailing
    form_class = MailingForm
    success_url = reverse_lazy("mailing:mailing_list")

    def form_valid(self, form):
        mailing = form.save()
        user = self.request.user
        mailing.owner = user
        mailing.save()
        return super().form_valid(form)


class MailingUpdateView(UpdateView):
    model = Mailing
    form_class = MailingForm
    success_url = reverse_lazy("mailing:mailing_list")

    def get_form_class(self):
        user = self.request.user
        """ checks if user is superuser"""
        if user.is_superuser:
            return MailingForm

        """ checks if owner """
        if user == self.object.owner:
            return MailingForm

        """ checks if active """
        if user.has_perm("mailing.can_deactivate_mailing"):
            return MailingManagerForm

        raise PermissionDenied


class MailingDeleteView(DeleteView):
    model = Mailing
    template_name = "mailing/mailing_confirm_delete.html"
    success_url = reverse_lazy("mailing:mailing_list")


class MailingAttemptListView(LoginRequiredMixin, ListView):
    model = Last_Mailing_Attempt
    template_name = "mailing/mailing_attempt_list.html"
    context_object_name = "attempts"

    def get_queryset(self):
        mailing_id = self.kwargs["mailing_id"]
        return Last_Mailing_Attempt.objects.filter(mailing_id=mailing_id)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        mailing_id = self.kwargs["mailing_id"]
        context["mailing"] = get_object_or_404(Mailing, pk=mailing_id)
        context["mailing_id"] = mailing_id
        return context