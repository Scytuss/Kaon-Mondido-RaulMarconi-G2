
from django import forms

from .models import (
    Food,
    MealLog,
    DailyCalorieGoal
)


# FOOD MANAGEMENT FORM
class FoodForm(forms.ModelForm):

    class Meta:
        model = Food

        fields = [
            'name',
            'serving_size',
            'calories',
            'protein',
            'carbohydrates',
            'fat',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Example: Chicken Adobo'
            }),

            'serving_size': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Example: 1 serving (100g)'
            }),

            'calories': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': '0',
                'step': '0.01'
            }),

            'protein': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': '0',
                'step': '0.01'
            }),

            'carbohydrates': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': '0',
                'step': '0.01'
            }),

            'fat': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': '0',
                'step': '0.01'
            }),
        }

        labels = {
            'name': 'Food Name',
            'serving_size': 'Serving Size',
            'calories': 'Calories (kcal)',
            'protein': 'Protein (g)',
            'carbohydrates': 'Carbohydrates (g)',
            'fat': 'Fat (g)',
        }

    def clean_name(self):

        name = self.cleaned_data['name'].strip()

        if not name:
            raise forms.ValidationError(
                'Food name cannot be empty.'
            )

        duplicate = Food.objects.filter(
            name__iexact=name
        ).exclude(
            pk=self.instance.pk
        )

        if duplicate.exists():
            raise forms.ValidationError(
                'A food with this name already exists.'
            )

        return name

    def clean_serving_size(self):

        serving_size = self.cleaned_data['serving_size'].strip()

        if not serving_size:
            raise forms.ValidationError(
                'Serving size cannot be empty.'
            )

        return serving_size


# MEAL LOG FORM
class MealLogForm(forms.ModelForm):

    class Meta:
        model = MealLog

        fields = ['food', 'servings']

        widgets = {
            'food': forms.Select(attrs={
                'class': 'form-input'
            }),

            'servings': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': '0.01',
                'step': '0.01',
                'placeholder': 'Number of servings'
            }),
        }

        labels = {
            'food': 'Select Filipino Dish',
            'servings': 'Number of Servings',
        }

    def clean_servings(self):

        servings = self.cleaned_data.get('servings')

        if servings is None or servings <= 0:
            raise forms.ValidationError(
                "Number of servings must be greater than zero."
            )

        return servings

    def clean_food(self):

        food = self.cleaned_data.get('food')

        if food is None:
            raise forms.ValidationError(
                "Please select a valid food."
            )

        return food


# DAILY CALORIE GOAL FORM
class DailyCalorieGoalForm(forms.ModelForm):

    class Meta:
        model = DailyCalorieGoal

        fields = ['target_calories']

        widgets = {
            'target_calories': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': '1',
                'placeholder': 'Enter your daily calorie goal'
            }),
        }

        labels = {
            'target_calories': 'Daily Calorie Goal'
        }

    def clean_target_calories(self):

        target = self.cleaned_data.get('target_calories')

        if target is None or target <= 0:
            raise forms.ValidationError(
                "Your daily calorie goal must be greater than zero."
            )

        return target
