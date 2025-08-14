# chat/routing.py

from django.urls import path
from .consumers import ChatConsumer 

websocket_urlpatterns = [
    # This pattern will match URLs like /ws/chat/room_name/
    path('ws/chat/<str:room_name>/', ChatConsumer.as_asgi()),
]
