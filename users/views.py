from django.shortcuts import get_object_or_404, render, redirect
from django.views import View
from django.urls import reverse_lazy

from social.models import FriendRequest
from social.views import FriendsListView
from users.models import CustomUser

from .forms import CustomUserCreationForm, ProfileUpdateForm
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin  # Import this!

# Create your views here.


class SignUpView(View):
    form_class = CustomUserCreationForm
    template_name = "registration/signup.html"

    def get(self, request, *args, **kwargs):

        form = self.form_class()
        return render(request, self.template_name, {"form": form})

    def post(self, request, *args, **kwargs):

        form = self.form_class(request.POST)

        if form.is_valid():
            form.save()

            return redirect("core:home")

        return render(request, self.template_name, {"form": form})


class LoginView(auth_views.LoginView):
    template_name = "registration/login.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["custom_message"] = "Welcome back!"
        return context


class ProfileView(View):
    def get(self, request, username):
        # Get the user whose profile is being viewed, or show a 404 error
        profile_user = get_object_or_404(CustomUser, username=username)

        # Get the friends of the user whose profile is being viewed
        friends = FriendsListView.get_friends(profile_user)

        # Determine the friendship status with the logged-in user
        friendship_status = "not_friends"
        if request.user != profile_user:
            if profile_user in FriendsListView.get_friends(request.user):
                friendship_status = "friends"
            elif FriendRequest.objects.filter(
                from_user=request.user,
                to_user=profile_user,
                is_accepted=False,
                is_rejected=False,
            ).exists():
                friendship_status = "request_sent"
            elif FriendRequest.objects.filter(
                from_user=profile_user,
                to_user=request.user,
                is_accepted=False,
                is_rejected=False,
            ).exists():
                friendship_status = "request_received"

        # Pass all the data to the template in a context dictionary
        context = {
            "profile_user": profile_user,
            "friends": friends,
            "friendship_status": friendship_status,
        }
        return render(request, "users/profile.html", context)


class ProfileUpdateView(View):
    def get(self, request, *args, **kwargs):
        form = ProfileUpdateForm(instance=request.user)
        return render(request, "users/edit_profile.html", {"form": form})

    def post(self, request, *args, **kwargs):
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect("accounts:profile", username=request.user.username)
        return render(request, "users/edit_profile.html", {"form": form})
