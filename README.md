
# Kaon - TESTS

## 1. Activate the Virtual Environment

```bash
.venv\Scripts\activate
```

## 2. Run the Tests

```bash
python manage.py test meals
```

If the Supabase test database cleanup causes an error, use:

```bash
python manage.py test meals --keepdb
```

## 3. Hardening Tests

The following tests cover the Meal Tracker hardening:

1. Meal Tracker requires login. 
2. Authenticated users can access the Meal Tracker.
3. Valid meal entries are accepted.
4. Invalid serving quantities are rejected.
5. Users can add meals.
6. Unauthenticated users cannot add meals.
7. Users cannot delete another user's meal.
8. Users can delete their own meals.
9. Invalid calorie goals are rejected.
10. Users can update their calorie goals.
11. Unauthenticated users cannot update calorie goals.
12. Nutrition calculations correctly account for servings.

## 4. Expected Result

A successful test run should display:

```text
Ran 12 tests

OK
```

## 5. http://127.0.0.1:8000/this-page-does-not-exist for 404, Trying to access the admin dashboard by doing http://127.0.0.1:8000/admin-dashboard/
