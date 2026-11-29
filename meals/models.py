from decimal import Decimal

from django.db import models
from django.db.models import Q
from django.conf import settings
from django.core.validators import MinValueValidator


class Food(models.Model):

    name = models.CharField(
        max_length=150,
        unique=True
    )

    serving_size = models.CharField(
        max_length=100
    )

    calories = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))]
    )

    protein = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))]
    )

    carbohydrates = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))]
    )

    fat = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['name']

        constraints = [
            models.CheckConstraint(
                condition=Q(calories__gte=0),
                name='food_calories_nonnegative'
            ),
            models.CheckConstraint(
                condition=Q(protein__gte=0),
                name='food_protein_nonnegative'
            ),
            models.CheckConstraint(
                condition=Q(carbohydrates__gte=0),
                name='food_carbs_nonnegative'
            ),
            models.CheckConstraint(
                condition=Q(fat__gte=0),
                name='food_fat_nonnegative'
            ),
        ]

    def __str__(self):
        return self.name


class MealLog(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='meal_logs'
    )

    food = models.ForeignKey(
        Food,
        on_delete=models.PROTECT,
        related_name='meal_logs'
    )

    servings = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=1,
        validators=[
            MinValueValidator(Decimal('0.01'))
        ]
    )

    date_logged = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['-date_logged']

        constraints = [
            models.CheckConstraint(
                condition=Q(servings__gt=0),
                name='meal_servings_greater_than_zero'
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.food.name}"

    @property
    def total_calories(self):
        return self.food.calories * self.servings

    @property
    def total_protein(self):
        return self.food.protein * self.servings

    @property
    def total_carbohydrates(self):
        return self.food.carbohydrates * self.servings

    @property
    def total_fat(self):
        return self.food.fat * self.servings


class DailyCalorieGoal(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='calorie_goal'
    )

    target_calories = models.PositiveIntegerField(
        default=2000,
        validators=[MinValueValidator(1)]
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(target_calories__gt=0),
                name='calorie_goal_greater_than_zero'
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.target_calories} calories"