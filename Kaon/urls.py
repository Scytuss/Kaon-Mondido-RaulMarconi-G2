from django.contrib import admin
from django.urls import path, include

urlpatterns = [

    path('django-admin/', admin.site.urls),

    path('', include('accounts.urls')),
    path('meals/', include('meals.urls')),

]

# Custom Error Handlers
handler404 = 'accounts.views.custom_404'
handler500 = 'accounts.views.custom_500'