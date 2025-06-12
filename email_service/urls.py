from django.urls import path, include
from email_service.views import ClientListView

urlpatterns = [
    path("", ClientListView.as_view(), name="Client_list"),
]