from decimal import Decimal

from django.views.decorators.http import require_POST
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.db import transaction

from .models import Food, MealLog, DailyCalorieGoal
from .forms import MealLogForm, DailyCalorieGoalForm


@login_required(login_url='login')
def meal_tracker(request):

    today = timezone.localdate()

    # Search Filipino dishes
    search_query = request.GET.get('q', '').strip()

    foods = Food.objects.all()

    if search_query:
        foods = foods.filter(
            name__icontains=search_query
        )

    # Get only the logged-in user's meals for today
    meal_logs = MealLog.objects.filter(
        user=request.user,
        date_logged__date=today
    ).select_related('food')

    # Calculate daily nutritional totals
    total_calories = Decimal('0')
    total_protein = Decimal('0')
    total_carbohydrates = Decimal('0')
    total_fat = Decimal('0')

    for meal in meal_logs:
        total_calories += meal.total_calories
        total_protein += meal.total_protein
        total_carbohydrates += meal.total_carbohydrates
        total_fat += meal.total_fat

    # Get or create the user's calorie goal
    calorie_goal, created = DailyCalorieGoal.objects.get_or_create(
        user=request.user
    )

    goal_form = DailyCalorieGoalForm(
        instance=calorie_goal
    )

    remaining_calories = (
        Decimal(calorie_goal.target_calories) - total_calories
    )

    if calorie_goal.target_calories > 0:
        calorie_percentage = min(
            float(total_calories) / calorie_goal.target_calories * 100,
            100
        )
    else:
        calorie_percentage = 0

    context = {
        'foods': foods,
        'search_query': search_query,
        'meal_logs': meal_logs,

        'meal_form': MealLogForm(),

        'goal_form': goal_form,
        'calorie_goal': calorie_goal,

        'total_calories': total_calories,
        'total_protein': total_protein,
        'total_carbohydrates': total_carbohydrates,
        'total_fat': total_fat,

        'remaining_calories': remaining_calories,
        'calorie_percentage': calorie_percentage,
    }

    return render(
        request,
        'meals/meal_tracker.html',
        context
    )


# ADD MEAL
@login_required(login_url='login')
@require_POST
def add_meal(request):

    form = MealLogForm(request.POST)

    if form.is_valid():

        with transaction.atomic():
            meal = form.save(commit=False)
            meal.user = request.user
            meal.save()

        messages.success(
            request,
            f'{meal.food.name} successfully added to your food log!'
        )

    else:
        messages.error(
            request,
            'Your meal could not be added. Please check your selected food and serving quantity. '
            + form.errors.as_text()
        )

    # Redirect after POST to prevent accidental form resubmission
    return redirect('meal_tracker')


# UPDATE DAILY CALORIE GOAL
@login_required(login_url='login')
@require_POST
def update_calorie_goal(request):

    with transaction.atomic():

        calorie_goal, created = DailyCalorieGoal.objects.get_or_create(
            user=request.user
        )

        form = DailyCalorieGoalForm(
            request.POST,
            instance=calorie_goal
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Your calorie goal has been updated.'
            )

        else:
            messages.error(
                request,
                'Your calorie goal could not be updated. Please enter a valid value. '
                + form.errors.as_text()
            )

    return redirect('meal_tracker')


# DELETE MEAL
@login_required(login_url='login')
@require_POST
def delete_meal(request, meal_id):

    # Only retrieve a meal belonging to the logged-in user
    meal = get_object_or_404(
        MealLog,
        id=meal_id,
        user=request.user
    )

    food_name = meal.food.name

    with transaction.atomic():
        meal.delete()

    messages.success(
        request,
        f'{food_name} was removed from your food log.'
    )

    return redirect('meal_tracker')