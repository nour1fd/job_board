from django.db import models
from django.conf import settings

# Create your models here.


class FriendRequest(models.Model):
    from_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="sent_requests", on_delete=models.CASCADE
    )
    to_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="received_requests",
        on_delete=models.CASCADE,
    )
    is_accepted = models.BooleanField(default=False)
    is_rejected = models.BooleanField(default=False)  # <-- Ensure this field is present

    created_at = models.DateTimeField(auto_now_add=True)
