from django.urls import path
from .views import HomeView, NotificationListView

app_name = "core"

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("notifications/", NotificationListView.as_view(), name="notifications_list"),
]
