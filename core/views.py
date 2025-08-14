from django.shortcuts import render
from django.views import View

from .models import Notification


# Create your views here.
class HomeView(View):
    """
    A simple view to render the site's home page.
    """

    def get(self, request, *args, **kwargs):
        # This view just renders the home.html template.
        return render(request, "core/home.html")


class NotificationListView(View):
 # Or whatever your login URL is named

    def get(self, request):
        # Get all notifications for the logged-in user
        notifications = Notification.objects.filter(recipient=request.user)

        # Mark them all as read when the user visits the page
        notifications.update(is_read=True)

        return render(
            request, "core/notifications_list.html", {"notifications": notifications}
        )
