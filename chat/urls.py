# chat/urls.py

from django.urls import path
from .views import StartChatView, ChatRoomView

app_name = 'chat'

urlpatterns = [
    # This URL starts a chat and redirects to the room
    path('start/<int:user_id>/', StartChatView.as_view(), name='start_chat'),
    # This is the actual chat room where messages are displayed
    path('room/<str:room_name>/', ChatRoomView.as_view(), name='chat_room'),
]
