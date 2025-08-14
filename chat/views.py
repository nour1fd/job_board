from django.shortcuts import render

# Create your views here.
# chat/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import ChatRoom, ChatMessage

User = get_user_model()

class StartChatView(LoginRequiredMixin, View):
    def get(self, request, user_id):
        other_user = get_object_or_404(User, id=user_id)
        
        # Prevent users from chatting with themselves
        if other_user == request.user:
            # Redirect to a safe page, like the user's own profile or home
            return redirect('accounts:profile', username=request.user.username)

        # Create a unique room name by sorting usernames alphabetically
        # This ensures that ('user1', 'user2') and ('user2', 'user1') result in the same room name
        usernames = sorted([request.user.username, other_user.username])
        room_name = f"chat_{usernames[0]}_{usernames[1]}"

        # Find or create the chat room
        chat_room, created = ChatRoom.objects.get_or_create(name=room_name)

        # If the room is newly created, add the participants
        if created:
            chat_room.participants.add(request.user, other_user)

        # Redirect to the chat room page
        return redirect('chat:chat_room', room_name=chat_room.name)

class ChatRoomView(LoginRequiredMixin, View):
    def get(self, request, room_name):
        # Find the chat room or return a 404
        chat_room = get_object_or_404(ChatRoom, name=room_name)
        
        # Ensure the logged-in user is a participant of the room
        if request.user not in chat_room.participants.all():
            # Handle unauthorized access, e.g., redirect or show an error
            return redirect('core:home') # Or some other appropriate page

        # Get all messages for the room
        messages = chat_room.messages.all()

        context = {
            'chat_room': chat_room,
            'messages': messages,
        }
        return render(request, 'chat_room.html', context)
