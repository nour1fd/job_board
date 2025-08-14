# from django.urls import reverse
# from django.views import View
# from django.shortcuts import render, redirect, get_object_or_404
# from django.contrib.auth import get_user_model
# from django.db.models import Q

# from core.models import Notification
# from .models import FriendRequest

# User = get_user_model()


# class UserSearchView(View):
#     def get(self, request):
#         query = request.GET.get("q", "")
#         users = []
#         if query:
#             # Find users who are not the current user and not already friends
#             friends = FriendsListView.get_friends(request.user)
#             friend_ids = [friend.id for friend in friends]

#             users = (
#                 User.objects.filter(username__icontains=query)
#                 .exclude(id=request.user.id)
#                 .exclude(id__in=friend_ids)
#             )
#         return render(
#             request, "user_search.html", {"users": users, "query": query}
#         )


# class SendFriendRequestView(View):
#     def post(self, request, user_id):
#         to_user = get_object_or_404(User, id=user_id)
#         if to_user != request.user:
#              friend_request, created = FriendRequest.objects.update_or_create(
#                 from_user=request.user,
#                 to_user=to_user,
#             )
#         if created:
#                 Notification.objects.create(
#                     recipient=to_user,
#                     actor=request.user,
#                     message=f"{request.user.username} sent you a friend request.",
#                     link=reverse('social:friend_requests')
#                 )
#         return redirect("social:user_search")


# class FriendRequestsView(View):
#     def get(self, request):
#         requests = FriendRequest.objects.filter(
#             to_user=request.user, is_accepted=False
#         )
#         return render(request, "friend_requests.html", {"requests": requests})


# class AcceptFriendRequestView(View):
#     def post(self, request, request_id):
#         friend_request = get_object_or_404(
#             FriendRequest, id=request_id, to_user=request.user
#         )
#         friend_request.is_accepted = True
#         friend_request.save()
#         Notification.objects.create(
#             recipient=friend_request.from_user,
#             actor=request.user,
#             message=f"{request.user.username} accepted your friend request.",
#             link=reverse('social:friends_list')
#         )
#         return redirect("social:friend_requests")


# class RejectFriendRequestView(View):
#     def post(self, request, request_id):
#         friend_request = get_object_or_404(
#             FriendRequest, id=request_id, to_user=request.user
#         )
#         friend_request.is_accepted = False
#         friend_request.save()
#         return redirect("social:friend_requests")


# class CancelFriendRequestView(View):
#     def post(self, request, request_id):
#         friend_request = get_object_or_404(
#             FriendRequest, id=request_id, from_user=request.user
#         )
#         friend_request.delete()
#         # Redirect to wherever sent requests are viewed, or back to search
#         return redirect("social:user_search")


# class UnfriendView(View):
#     def post(self, request, user_id):
#         friend_to_remove = get_object_or_404(User, id=user_id)
#         friend_request = FriendRequest.objects.filter(
#             (
#                 Q(from_user=request.user, to_user=friend_to_remove)
#                 | Q(from_user=friend_to_remove, to_user=request.user)
#             ),
#             is_accepted=True,
#         ).first()

#         if friend_request:
#             friend_request.delete()

#         return redirect("social:friends_list")


# class FriendsListView(View):
#     @staticmethod
#     def get_friends(user):
#         """A helper method to get a user's friends."""
#         accepted_requests = FriendRequest.objects.filter(
#             Q(from_user=user) | Q(to_user=user), is_accepted=True
#         )
#         friend_ids = set()
#         for fr in accepted_requests:
#             friend_ids.add(fr.to_user.id if fr.from_user == user else fr.from_user.id)

#         return User.objects.filter(id__in=friend_ids)

#     def get(self, request):
#         friends = self.get_friends(request.user)
#         return render(request, "friends_list.html", {"friends": friends})
from django.urls import reverse
from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.db.models import Q

from core.models import Notification
from .models import FriendRequest

User = get_user_model()


class UserSearchView(View):
    def get(self, request):
        query = request.GET.get("q", "")
        users = []
        if query:
            friends = FriendsListView.get_friends(request.user)
            friend_ids = [friend.id for friend in friends]

            users = (
                User.objects.filter(username__icontains=query)
                .exclude(id=request.user.id)
                .exclude(id__in=friend_ids)
            )
        # The template path should be namespaced for clarity
        return render(request, "user_search.html", {"users": users, "query": query})


class SendFriendRequestView(View):
    def post(self, request, user_id):
        to_user = get_object_or_404(User, id=user_id)
        if to_user != request.user:
            # When sending a request, we must reset the is_rejected status to False.
            # This allows a user to re-send a request after it was rejected.
            friend_request, created = FriendRequest.objects.update_or_create(
                from_user=request.user,
                to_user=to_user,
                # <-- MODIFIED: Use defaults to set status on creation/update
                defaults={"is_accepted": False, "is_rejected": False},
            )

            # <-- MODIFIED: The notification logic was slightly indented incorrectly.
            # It should only trigger if a *new* request is created.
            if created:
                Notification.objects.create(
                    recipient=to_user,
                    actor=request.user,
                    message=f"{request.user.username} sent you a friend request.",
                    link=reverse("social:friend_requests"),
                )
        return redirect("social:user_search")


class FriendRequestsView(View):
    def get(self, request):
        # <-- MODIFIED: We must filter out rejected requests from this view.
        # The user should only see *pending* requests.
        requests = FriendRequest.objects.filter(
            to_user=request.user,
            is_accepted=False,
            is_rejected=False,  # <-- This is the crucial addition
        )
        # The template path should be namespaced
        return render(request, "friend_requests.html", {"requests": requests})


class AcceptFriendRequestView(View):
    def post(self, request, request_id):
        friend_request = get_object_or_404(
            FriendRequest, id=request_id, to_user=request.user
        )
        friend_request.is_accepted = True
        friend_request.is_rejected = (
            False  # <-- MODIFIED: Good practice to ensure it's not marked as rejected.
        )
        friend_request.save()

        Notification.objects.create(
            recipient=friend_request.from_user,
            actor=request.user,
            message=f"{request.user.username} accepted your friend request.",
            link=reverse("social:friends_list"),
        )
        return redirect("social:friend_requests")


class RejectFriendRequestView(View):
    def post(self, request, request_id):
        friend_request = get_object_or_404(
            FriendRequest, id=request_id, to_user=request.user
        )
        # <-- MODIFIED: This is the main logic for rejecting.
        # Instead of setting is_accepted to False (which is already is),
        # we set is_rejected to True.
        friend_request.is_rejected = True
        friend_request.is_accepted = False  # Ensure accepted is false
        friend_request.save()
        return redirect("social:friend_requests")


# No changes needed for CancelFriendRequestView, UnfriendView, or FriendsListView
# They correctly handle deletion or filter only for is_accepted=True.


class CancelFriendRequestView(View):
    def post(self, request, request_id):
        friend_request = get_object_or_404(
            FriendRequest, id=request_id, from_user=request.user
        )
        friend_request.delete()
        return redirect("social:user_search")


class UnfriendView(View):
    def post(self, request, user_id):
        friend_to_remove = get_object_or_404(User, id=user_id)
        friend_request = FriendRequest.objects.filter(
            (
                Q(from_user=request.user, to_user=friend_to_remove)
                | Q(from_user=friend_to_remove, to_user=request.user)
            ),
            is_accepted=True,
        ).first()

        if friend_request:
            friend_request.delete()

        return redirect("social:friends_list")


# class FriendsListView(View):
#     @staticmethod
#     def get_friends(user):
#         accepted_requests = FriendRequest.objects.filter(
#             Q(from_user=user) | Q(to_user=user), is_accepted=True
#         )
#         friend_ids = set()
#         for fr in accepted_requests:
#             friend_ids.add(fr.to_user.id if fr.from_user == user else fr.from_user.id)

#         return User.objects.filter(id__in=friend_ids)


#     def get(self, request):
#         friends = self.get_friends(request.user)
#         # The template path should be namespaced
#         return render(request, "friends_list.html", {"friends": friends})
class FriendsListView(View):
    def get(self, request):
        friends = User.objects.filter(
            Q(
                id__in=FriendRequest.objects.filter(
                    from_user=request.user, is_accepted=True
                ).values("to_user_id")
            )
            | Q(
                id__in=FriendRequest.objects.filter(
                    to_user=request.user, is_accepted=True
                ).values("from_user_id")
            )
        )
        return render(request, "friends_list.html", {"friends": friends})
