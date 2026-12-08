#Kaon - Deployed

## 1. DEPLOYMENT LINK: https://kaon.onrender.com/

## 2. TEST ACCOUNTS (PER ROLE):
Admin - scytus
Admin password - RaulGwapo23-_
User - scytus1
User password - Raulgwapo23

## 3. DEPLOYMENT STEPS:
## Deployment Guide

Kaon is deployed using **Render** for application hosting and **Supabase PostgreSQL** for its production database.

1. Prerequisites

Before deploying, make sure you have:

- A GitHub account.
- A GitHub repository containing the Kaon project.
- A Supabase account and PostgreSQL database.
- A Render account connected to GitHub.
- A `requirements.txt` file containing the project's dependencies.

2. Prepare the Project for Deployment

Make sure the project includes the required production dependencies in `requirements.txt`:

```txt
Django==6.1.3
psycopg[binary]==3.3.9
python-dotenv==1.2.4
gunicorn==27.0.1
whitenoise==6.12.0
```

The Django production settings should:

- Set `DEBUG=False`.
- Load the secret key and database credentials from environment variables.
- Configure `ALLOWED_HOSTS`.
- Configure `CSRF_TRUSTED_ORIGINS`.
- Use Supabase PostgreSQL as the database.
- Configure WhiteNoise for static file handling.
- Enable HTTPS-related production security settings.

Make sure `.env` is included in `.gitignore`. Never commit actual passwords, database credentials, or secret keys to GitHub.

3. Configure the Supabase Database

1. Create a Supabase project.
2. Open the project's database connection settings.
3. Obtain the PostgreSQL connection details.
4. Use the appropriate connection information for the Render environment variables.
5. Ensure the database connection uses SSL.

The application uses Supabase PostgreSQL to store user accounts, food entries, meal logs, and daily calorie goals.

4. Push the Project to GitHub

1. Commit the production configuration changes.
2. Push the deployment changes to GitHub.
3. Merge the deployment branch into `develop`.
4. Merge `develop` into `main`.
5. Confirm that the latest deployment-ready version is available on the `main` branch.

5. Create a Web Service on Render

1. Log in to [Render](https://render.com/).
2. Connect your GitHub account if it is not connected yet.
3. Select **New → Web Service**.
4. Select the Kaon GitHub repository.
5. Configure the service:

| Setting | Value |
|---|---|
| Name | Kaon |
| Branch | `main` |
| Runtime | Python |
| Instance Type | Free |

### 6. Configure the Build and Start Commands

Set the following commands in the Render service settings.

**Build Command:**

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
```

**Start Command:**

```bash
gunicorn Kaon.wsgi:application
```

The build command installs dependencies, collects static files, and applies database migrations. The start command runs Django using Gunicorn.

7. Configure Environment Variables

In the Render service dashboard, open **Environment → Environment Variables** and configure the following:

| Variable | Value |
|---|---|
| `DJANGO_SECRET_KEY` | Your generated production secret key |
| `DJANGO_DEBUG` | `False` |
| `DJANGO_SECURE_SSL_REDIRECT` | `True` |
| `ALLOWED_HOSTS` | `kaon.onrender.com` |
| `CSRF_TRUSTED_ORIGINS` | `https://kaon.onrender.com` |
| `DB_NAME` | `postgres` |
| `DB_USER` | Supabase database username |
| `DB_PASSWORD` | Supabase database password |
| `DB_HOST` | Supabase database host |
| `DB_PORT` | `5432` |

**Important:** Never include actual secret keys or database passwords in this README or in the public GitHub repository.

8. Deploy the Application

1. Save the Render configuration and environment variables.
2. Start the deployment using the latest commit from the `main` branch.
3. Monitor the deployment logs.
4. Wait for the build and application startup to complete.
5. Confirm that Render reports the service as live.

9. Access the Deployed Application

Once deployment is successful, access Kaon through its public HTTPS URL:

**Deployment URL:** https://kaon.onrender.com

The application is hosted online, so users do not need to run the Django development server locally to access it.

10. Verify the Deployment

After deployment, test the following:

- User registration.
- User login and logout.
- Dashboard access.
- Meal logging.
- Daily calorie goal management.
- Food catalogue management for administrators.
- Database connectivity and data persistence.
- Static files and CSS loading.
- Custom 404 error page.
- Access through an incognito browser window.

**Note:** Kaon uses Render's free hosting plan. The service may spin down after a period of inactivity and take some time to respond when accessed again.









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
