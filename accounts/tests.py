
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from accounts.models import Profile
from meals.models import Food, MealLog


User = get_user_model()


class AdminFoodManagementTests(TestCase):

    def setUp(self):

        self.admin = User.objects.create_superuser(
            username='adminuser',
            email='admin@example.com',
            password='AdminPassword123!'
        )

        self.member = User.objects.create_user(
            username='memberuser',
            email='member@example.com',
            password='MemberPassword123!'
        )

        self.food = Food.objects.create(
            name='Chicken Adobo',
            serving_size='1 serving',
            calories=Decimal('250.00'),
            protein=Decimal('25.00'),
            carbohydrates=Decimal('10.00'),
            fat=Decimal('12.00')
        )

    def test_admin_can_access_admin_dashboard(self):

        self.client.login(
            username='adminuser',
            password='AdminPassword123!'
        )

        response = self.client.get(
            reverse('admin_dashboard')
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Food Management')

    def test_member_cannot_access_admin_dashboard(self):

        self.client.login(
            username='memberuser',
            password='MemberPassword123!'
        )

        response = self.client.get(
            reverse('admin_dashboard')
        )

        self.assertRedirects(
            response,
            reverse('member_dashboard')
        )

    def test_member_cannot_access_food_management(self):

        self.client.login(
            username='memberuser',
            password='MemberPassword123!'
        )

        response = self.client.get(
            reverse('admin_food_management')
        )

        self.assertRedirects(
            response,
            reverse('member_dashboard')
        )

    def test_admin_can_add_food(self):

        self.client.login(
            username='adminuser',
            password='AdminPassword123!'
        )

        response = self.client.post(
            reverse('admin_add_food'),
            {
                'name': 'Sinigang',
                'serving_size': '1 bowl',
                'calories': '180.00',
                'protein': '15.00',
                'carbohydrates': '12.00',
                'fat': '6.00',
            }
        )

        self.assertRedirects(
            response,
            reverse('admin_food_management')
        )

        self.assertTrue(
            Food.objects.filter(name='Sinigang').exists()
        )

    def test_admin_can_edit_food(self):

        self.client.login(
            username='adminuser',
            password='AdminPassword123!'
        )

        response = self.client.post(
            reverse(
                'admin_edit_food',
                args=[self.food.id]
            ),
            {
                'name': 'Chicken Adobo Updated',
                'serving_size': '1 plate',
                'calories': '300.00',
                'protein': '30.00',
                'carbohydrates': '15.00',
                'fat': '14.00',
            }
        )

        self.assertRedirects(
            response,
            reverse('admin_food_management')
        )

        self.food.refresh_from_db()

        self.assertEqual(
            self.food.name,
            'Chicken Adobo Updated'
        )

        self.assertEqual(
            self.food.calories,
            Decimal('300.00')
        )

    def test_admin_can_delete_unused_food(self):

        self.client.login(
            username='adminuser',
            password='AdminPassword123!'
        )

        response = self.client.post(
            reverse(
                'admin_delete_food',
                args=[self.food.id]
            )
        )

        self.assertRedirects(
            response,
            reverse('admin_food_management')
        )

        self.assertFalse(
            Food.objects.filter(id=self.food.id).exists()
        )

    def test_admin_cannot_delete_food_used_in_meal_log(self):

        MealLog.objects.create(
            user=self.member,
            food=self.food,
            servings=Decimal('1.00')
        )

        self.client.login(
            username='adminuser',
            password='AdminPassword123!'
        )

        response = self.client.post(
            reverse(
                'admin_delete_food',
                args=[self.food.id]
            )
        )

        self.assertRedirects(
            response,
            reverse('admin_food_management')
        )

        self.assertTrue(
            Food.objects.filter(id=self.food.id).exists()
        )

    def test_member_cannot_add_food(self):

        self.client.login(
            username='memberuser',
            password='MemberPassword123!'
        )

        response = self.client.post(
            reverse('admin_add_food'),
            {
                'name': 'Sinigang',
                'serving_size': '1 bowl',
                'calories': '180.00',
                'protein': '15.00',
                'carbohydrates': '12.00',
                'fat': '6.00',
            }
        )

        self.assertFalse(
            Food.objects.filter(name='Sinigang').exists()
        )
