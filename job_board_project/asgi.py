"""
ASGI config for job_board_project project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import chat.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_board_project.settings')

# application = ProtocolTypeRouter({
#     # Django's ASGI application to handle standard HTTP requests
#     "http": get_asgi_application( ),

#     # WebSocket chat handler
#     "websocket": AuthMiddlewareStack(
#         URLRouter(
#             chat.routing.websocket_urlpatterns
#         )
#     ),
# }) 
# job_board_project/asgi.py

import os
from django.core.asgi import get_asgi_application

# --- Step 1: Move the Channels imports down ---
# We will import these later, inside a function.
# from channels.routing import ProtocolTypeRouter, URLRouter
# from channels.auth import AuthMiddlewareStack
# import chat.routing

# --- Step 2: Set up the environment and get the default HTTP application FIRST ---
# This is the crucial part. This line initializes Django's settings.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_board_project.settings')
http_application = get_asgi_application( )

# --- Step 3: Now that settings are configured, we can safely import Channels modules ---
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import chat.routing

# --- Step 4: Define the main application router ---
application = ProtocolTypeRouter({
    # Use the http_application we created earlier
    "http": http_application,

    # WebSocket chat handler
    "websocket": AuthMiddlewareStack(
        URLRouter(
            chat.routing.websocket_urlpatterns
         )
    ),
})
