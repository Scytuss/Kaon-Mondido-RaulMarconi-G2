from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db import transaction

from .forms import (
    RegistrationForm,
    UserProfileForm,
    ProfileForm,
    LoginForm
)

from .models import Profile


def get_user_profile(user):
    role = 'ADMIN' if user.is_superuser else 'MEMBER'

    profile, created = Profile.objects.get_or_create(
        user=user,
        defaults={'role': role}
    )

    return profile


# REGISTRATION
def register_view(request):

    if request.method == 'POST':

        form = RegistrationForm(request.POST)

        if form.is_valid():

            with transaction.atomic():
                form.save()

            messages.success(
                request,
                "Your Kaon account has been created successfully!"
            )

            return redirect('login')

        messages.error(
            request,
            "Please correct the errors in the registration form."
        )

    else:
        form = RegistrationForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


# LOGIN
def login_view(request):

    if request.method == 'POST':

        form = LoginForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()

            login(request, user)

            messages.success(
                request,
                "Welcome back to Kaon!"
            )

            return redirect('dashboard')

        messages.error(
            request,
            "Invalid username or password."
        )

    else:
        form = LoginForm()

    return render(
        request,
        'accounts/login.html',
        {'form': form}
    )


# LOGOUT
@login_required
@require_POST
def logout_view(request):

    logout(request)

    messages.success(
        request,
        "You have successfully logged out."
    )

    return redirect('login')


# DASHBOARD REDIRECT
@login_required
def dashboard_view(request):

    profile = get_user_profile(request.user)

    if profile.role == 'ADMIN':
        return redirect('admin_dashboard')

    return redirect('member_dashboard')


# ADMIN DASHBOARD
@login_required
def admin_dashboard(request):

    profile = get_user_profile(request.user)

    if profile.role != 'ADMIN':

        messages.error(
            request,
            "You are not authorized to access the Admin Dashboard."
        )

        return redirect('member_dashboard')

    return render(
        request,
        'accounts/admin_dashboard.html'
    )


# MEMBER DASHBOARD
@login_required
def member_dashboard(request):

    profile = get_user_profile(request.user)

    if profile.role != 'MEMBER':

        messages.error(
            request,
            "You are not authorized to access the Member Dashboard."
        )

        return redirect('admin_dashboard')

    return render(
        request,
        'accounts/member_dashboard.html'
    )


# VIEW PROFILE
@login_required
def profile_view(request):

    profile = get_user_profile(request.user)

    return render(
        request,
        'accounts/profile.html',
        {
            'user': request.user,
            'profile': profile,
            'edit_mode': False
        }
    )


# EDIT PROFILE
@login_required
def edit_profile(request):

    user = request.user
    profile = get_user_profile(user)

    if request.method == 'POST':

        user_form = UserProfileForm(
            request.POST,
            instance=user
        )

        profile_form = ProfileForm(
            request.POST,
            instance=profile
        )

        if user_form.is_valid() and profile_form.is_valid():

            with transaction.atomic():
                user_form.save()
                profile_form.save()

            messages.success(
                request,
                "Your profile has been updated successfully!"
            )

            return redirect('profile')

        messages.error(
            request,
            "Your profile could not be updated. Please check the information entered."
        )

    else:

        user_form = UserProfileForm(instance=user)
        profile_form = ProfileForm(instance=profile)

    return render(
        request,
        'accounts/profile.html',
        {
            'user': user,
            'profile': profile,
            'user_form': user_form,
            'profile_form': profile_form,
            'edit_mode': True
        }
    )


# CUSTOM ERROR PAGES
def custom_404(request, exception):
    return render(request, '404.html', status=404)


def custom_500(request):
    return render(request, '500.html', status=500)