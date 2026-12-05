
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db import transaction
from django.db.models.deletion import ProtectedError
from django.utils import timezone

from .forms import (
    RegistrationForm,
    UserProfileForm,
    ProfileForm,
    LoginForm
)

from .models import Profile

from meals.models import Food, MealLog
from meals.forms import FoodForm


User = get_user_model()


# GET USER PROFILE
def get_user_profile(user):

    role = 'ADMIN' if user.is_superuser else 'MEMBER'

    profile, created = Profile.objects.get_or_create(
        user=user,
        defaults={'role': role}
    )

    return profile


# CHECK ADMIN PERMISSION
def user_is_admin(user):

    if not user.is_authenticated:
        return False

    profile = get_user_profile(user)

    return user.is_superuser or profile.role == 'ADMIN'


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

    if user_is_admin(request.user):
        return redirect('admin_dashboard')

    return redirect('member_dashboard')


# ADMIN DASHBOARD
@login_required
def admin_dashboard(request):

    if not user_is_admin(request.user):

        messages.error(
            request,
            "You are not authorized to access the Admin Dashboard."
        )

        return redirect('member_dashboard')

    today = timezone.localdate()

    context = {
        'total_users': User.objects.count(),

        'total_foods': Food.objects.count(),

        'total_meal_logs': MealLog.objects.count(),

        'today_meal_logs': MealLog.objects.filter(
            date_logged__date=today
        ).count(),
    }

    return render(
        request,
        'accounts/admin_dashboard.html',
        context
    )


# ADMIN FOOD MANAGEMENT
@login_required
def admin_food_management(request):

    if not user_is_admin(request.user):

        messages.error(
            request,
            "You are not authorized to access Food Management."
        )

        return redirect('member_dashboard')

    search_query = request.GET.get('q', '').strip()

    foods = Food.objects.all()

    if search_query:
        foods = foods.filter(
            name__icontains=search_query
        )

    editing_food = None

    edit_id = request.GET.get('edit')

    if edit_id:
        editing_food = get_object_or_404(
            Food,
            pk=edit_id
        )

    if editing_food:
        food_form = FoodForm(instance=editing_food)
    else:
        food_form = FoodForm()

    context = {
        'foods': foods,
        'food_form': food_form,
        'editing_food': editing_food,
        'search_query': search_query,
    }

    return render(
        request,
        'accounts/admin_foods.html',
        context
    )


# ADD FOOD
@login_required
@require_POST
def admin_add_food(request):

    if not user_is_admin(request.user):

        messages.error(
            request,
            "You are not authorized to add food items."
        )

        return redirect('member_dashboard')

    form = FoodForm(request.POST)

    if form.is_valid():

        with transaction.atomic():
            food = form.save()

        messages.success(
            request,
            f'{food.name} has been added to the food database.'
        )

    else:

        messages.error(
            request,
            'Food could not be added. Please check the information entered.'
        )

    return redirect('admin_food_management')


# EDIT FOOD
@login_required
@require_POST
def admin_edit_food(request, food_id):

    if not user_is_admin(request.user):

        messages.error(
            request,
            "You are not authorized to edit food items."
        )

        return redirect('member_dashboard')

    food = get_object_or_404(
        Food,
        pk=food_id
    )

    form = FoodForm(
        request.POST,
        instance=food
    )

    if form.is_valid():

        with transaction.atomic():
            updated_food = form.save()

        messages.success(
            request,
            f'{updated_food.name} has been updated successfully.'
        )

    else:

        messages.error(
            request,
            'Food could not be updated. Please check the information entered.'
        )

    return redirect('admin_food_management')


# DELETE FOOD
@login_required
@require_POST
def admin_delete_food(request, food_id):

    if not user_is_admin(request.user):

        messages.error(
            request,
            "You are not authorized to delete food items."
        )

        return redirect('member_dashboard')

    food = get_object_or_404(
        Food,
        pk=food_id
    )

    food_name = food.name

    try:

        with transaction.atomic():
            food.delete()

        messages.success(
            request,
            f'{food_name} has been deleted from the food database.'
        )

    except ProtectedError:

        messages.error(
            request,
            f'{food_name} cannot be deleted because it is already used in existing meal logs.'
        )

    return redirect('admin_food_management')


# MEMBER DASHBOARD
@login_required
def member_dashboard(request):

    if user_is_admin(request.user):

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

    return render(
        request,
        '404.html',
        status=404
    )


def custom_500(request):

    return render(
        request,
        '500.html',
        status=500
    )
