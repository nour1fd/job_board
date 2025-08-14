from django.urls import path
from .views import (
    UserSearchView,
    SendFriendRequestView,
    
FriendRequestsView,
    AcceptFriendRequestView,
    RejectFriendRequestView,
    CancelFriendRequestView,
    UnfriendView,
    FriendsListView
)
app_name = "social"
urlpatterns = [
    path('search/', UserSearchView.as_view(), name='user_search'),
    path('add-friend/<int:user_id>/', SendFriendRequestView.as_view(), name='send_friend_request'),
    path('requests/', FriendRequestsView.as_view(), name='friend_requests'),
    path('requests/accept/<int:request_id>/', AcceptFriendRequestView.as_view(), name='accept_friend_request'),
    path('requests/reject/<int:request_id>/', RejectFriendRequestView.as_view(), name='reject_friend_request'),
    path('requests/cancel/<int:request_id>/', CancelFriendRequestView.as_view(), name='cancel_friend_request'),
    path('unfriend/<int:user_id>/', UnfriendView.as_view(), name='unfriend'),
    path('friends/', FriendsListView.as_view(), name='friends_list'),
]
