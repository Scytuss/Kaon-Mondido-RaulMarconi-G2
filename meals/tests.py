
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import Food, MealLog, DailyCalorieGoal
from .forms import MealLogForm, DailyCalorieGoalForm


User = get_user_model()


class MealTrackerTests(TestCase):

    def setUp(self):
        # Create two users for testing ownership and access control.
        self.user = User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='TestPassword123!'
        )

        self.other_user = User.objects.create_user(
            username='otheruser',
            email='otheruser@example.com',
            password='TestPassword123!'
        )

        # Create a sample Filipino food.
        self.food = Food.objects.create(
            name='Chicken Adobo',
            serving_size='1 serving',
            calories=Decimal('250.00'),
            protein=Decimal('25.00'),
            carbohydrates=Decimal('10.00'),
            fat=Decimal('12.00')
        )

    # 1. Test that the meal tracker requires login.
    def test_meal_tracker_requires_login(self):
        response = self.client.get(reverse('meal_tracker'))

        self.assertEqual(response.status_code, 302)

    # 2. Test that a logged-in user can access the meal tracker.
    def test_logged_in_user_can_access_meal_tracker(self):
        self.client.login(
            username='testuser',
            password='TestPassword123!'
        )

        response = self.client.get(reverse('meal_tracker'))

        self.assertEqual(response.status_code, 200)

    # 3. Test valid meal form input.
    def test_valid_meal_form(self):
        form = MealLogForm(data={
            'food': self.food.id,
            'servings': '2.00'
        })

        self.assertTrue(form.is_valid())

    # 4. Test invalid meal form input.
    def test_invalid_meal_form_with_zero_servings(self):
        form = MealLogForm(data={
            'food': self.food.id,
            'servings': '0'
        })

        self.assertFalse(form.is_valid())

    # 5. Test that a meal can be successfully added.
    def test_user_can_add_meal(self):
        self.client.login(
            username='testuser',
            password='TestPassword123!'
        )

        response = self.client.post(
            reverse('add_meal'),
            {
                'food': self.food.id,
                'servings': '2.00'
            }
        )

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            MealLog.objects.filter(user=self.user).count(),
            1
        )

    # 6. Test that an unauthenticated user cannot add a meal.
    def test_unauthenticated_user_cannot_add_meal(self):
        response = self.client.post(
            reverse('add_meal'),
            {
                'food': self.food.id,
                'servings': '1.00'
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(MealLog.objects.count(), 0)

    # 7. Test that a user cannot delete another user's meal.
    def test_user_cannot_delete_another_users_meal(self):
        other_meal = MealLog.objects.create(
            user=self.other_user,
            food=self.food,
            servings=Decimal('1.00')
        )

        self.client.login(
            username='testuser',
            password='TestPassword123!'
        )

        response = self.client.post(
            reverse('delete_meal', args=[other_meal.id])
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            MealLog.objects.filter(id=other_meal.id).exists()
        )

    # 8. Test that a user can delete their own meal.
    def test_user_can_delete_own_meal(self):
        meal = MealLog.objects.create(
            user=self.user,
            food=self.food,
            servings=Decimal('1.00')
        )

        self.client.login(
            username='testuser',
            password='TestPassword123!'
        )

        response = self.client.post(
            reverse('delete_meal', args=[meal.id])
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            MealLog.objects.filter(id=meal.id).exists()
        )

    # 9. Test that invalid calorie goal input is rejected.
    def test_invalid_calorie_goal_form(self):
        form = DailyCalorieGoalForm(data={
            'target_calories': '0'
        })

        self.assertFalse(form.is_valid())

    # 10. Test that a user can update their calorie goal.
    def test_user_can_update_calorie_goal(self):
        self.client.login(
            username='testuser',
            password='TestPassword123!'
        )

        response = self.client.post(
            reverse('update_calorie_goal'),
            {
                'target_calories': '2500'
            }
        )

        self.assertEqual(response.status_code, 302)

        goal = DailyCalorieGoal.objects.get(user=self.user)

        self.assertEqual(goal.target_calories, 2500)

    # 11. Test that a user cannot update their goal without logging in.
    def test_unauthenticated_user_cannot_update_calorie_goal(self):
        response = self.client.post(
            reverse('update_calorie_goal'),
            {
                'target_calories': '2500'
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(DailyCalorieGoal.objects.count(), 0)

    # 12. Test that nutrition values are calculated correctly.
    def test_meal_nutrition_calculation(self):
        meal = MealLog.objects.create(
            user=self.user,
            food=self.food,
            servings=Decimal('2.00')
        )

        self.assertEqual(
            meal.total_calories,
            Decimal('500.0000')
        )

        self.assertEqual(
            meal.total_protein,
            Decimal('50.0000')
        )

        self.assertEqual(
            meal.total_carbohydrates,
            Decimal('20.0000')
        )

        self.assertEqual(
            meal.total_fat,
            Decimal('24.0000')
        )
