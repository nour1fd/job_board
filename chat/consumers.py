# # chat/consumers.py

# import json
# from channels.generic.websocket import AsyncWebsocketConsumer
# from channels.db import database_sync_to_async
# from django.contrib.auth import get_user_model
# from .models import ChatRoom, ChatMessage

# User = get_user_model()


# class ChatConsumer(AsyncWebsocketConsumer):
#     async def connect(self):
#         # Get the room name from the URL
#         self.room_name = self.scope["url_route"]["kwargs"]["room_name"]
#         self.room_group_name = f"chat_{self.room_name}"

#         # Check if the user is authenticated
#         if self.scope["user"].is_anonymous:
#             await self.close()
#         else:
#             # Add the user's channel to the room group
#             await self.channel_layer.group_add(self.room_group_name, self.channel_name)
#             await self.accept()

#     async def disconnect(self, close_code):
#         # Remove the user's channel from the room group
#         await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

#     # This function is called when the WebSocket receives a message from a client
#     async def receive(self, text_data):
#         text_data_json = json.loads(text_data)
#         message_content = text_data_json["message"]
#         author = self.scope["user"]

#         # Save the message to the database
#         new_message = await self.save_message(author, message_content)

#         # Send the message to the entire room group
#         await self.channel_layer.group_send(
#             self.room_group_name,
#             {
#                 "type": "chat_message",  # This calls the chat_message method below
#                 "message": new_message.content,
#                 "author": new_message.author.username,
#                 "timestamp": new_message.timestamp.strftime(
#                     "%I:%M %p"
#                 ),  # Format the time
#             },
#         )

#     # This function is called when the group sends a message to this consumer
#     async def chat_message(self, event):
#         message = event["message"]
#         author = event["author"]
#         timestamp = event["timestamp"]

#         # Send the message to the client's WebSocket
#         await self.send(
#             text_data=json.dumps(
#                 {
#                     "message": message,
#                     "author": author,
#                     "timestamp": timestamp,
#                 }
#             )
#         )

#     # Helper method to save messages to the database asynchronously
#     @database_sync_to_async
#     def save_message(self, author, content):
#         room = ChatRoom.objects.get(name=self.room_name)
#         return ChatMessage.objects.create(room=room, author=author, content=content)
# chat/consumers.py

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from django.urls import reverse

# Import the Notification model from your core app
from core.models import Notification
from .models import ChatRoom, ChatMessage

User = get_user_model()

# This is a synchronous function that will handle all database operations safely.
def save_message_and_create_notification(room_name, author, message_content):
    """
    This function does three things in a safe, synchronous environment:
    1. Saves the new chat message to the database.
    2. Creates a notification for the other user in the room.
    3. Returns the newly created message object.
    """
    print(f"SYNC: Saving message for room '{room_name}'")
    
    # 1. Get the necessary objects from the database
    room = ChatRoom.objects.get(name=room_name)
    
    # 2. Save the new chat message
    new_message = ChatMessage.objects.create(
        room=room,
        author=author,
        content=message_content
    )
    print("SYNC: Message saved.")

    # 3. Create a notification for the other user in the room
    # Find the recipient by excluding the author from the room's participants
    recipient = room.participants.exclude(id=author.id).first()
    
    if recipient:
        print(f"SYNC: Found recipient '{recipient.username}'. Creating notification.")
        # Generate a direct link to the chat room for the notification
        notification_link = reverse('chat:chat_room', kwargs={'room_name': room.name})
        
        Notification.objects.create(
            recipient=recipient,
            actor=author,
            message=f"You have a new message from {author.username}.",
            link=notification_link
        )
        print("SYNC: Notification created successfully.")
    else:
        print("SYNC: WARNING - No recipient found. Could not create notification.")
    
    # 4. Return the new message object
    return new_message


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope["url_route"]["kwargs"]["room_name"]
        self.room_group_name = f"chat_{self.room_name}"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    # This 'receive' method is now clean and uses our helper function
    async def receive(self, text_data):
        try:
            text_data_json = json.loads(text_data)
            message_content = text_data_json["message"]
            author = self.scope["user"]

            # Call our synchronous helper function in an async-safe way.
            # This function now handles BOTH saving the message AND creating the notification.
            new_message = await database_sync_to_async(save_message_and_create_notification)(
                self.room_name, author, message_content
            )

            # Broadcast the message data to the room group
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat_message",
                    "message": new_message.content,
                    "author": new_message.author.username,
                    "timestamp": new_message.timestamp.strftime("%I:%M %p"),
                }
            )
        except Exception as e:
            print(f"!!! ERROR in receive method: {e} !!!")

    # This method sends the broadcasted message to the client
    async def chat_message(self, event):
        # This part is the same as your working version
        await self.send(text_data=json.dumps({
            "message": event["message"],
            "author": event["author"],
            "timestamp": event["timestamp"],
        }))
