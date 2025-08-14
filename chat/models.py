# chat/models.py

from django.db import models
from django.conf import settings

class ChatRoom(models.Model):
    """
    A model for a chat room. For one-on-one chats, it will involve two participants.
    """
    name = models.CharField(max_length=255, unique=True, help_text="A unique name for the chat room.")
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='chat_rooms',
        help_text="Users who are part of this chat."
    )

    def __str__(self):
        return self.name

class ChatMessage(models.Model):
    """
    A model for a single message within a chat room.
    """
    room = models.ForeignKey(
        ChatRoom,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='authored_messages'
    )
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('timestamp',) # Order messages by when they were sent

    def __str__(self):
        return f"{self.author.username}: {self.content[:20]}..."
