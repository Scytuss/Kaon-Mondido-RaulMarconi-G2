
from django import forms
from django.core.validators import MinValueValidator
from .models import MealLog, DailyCalorieGoal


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
