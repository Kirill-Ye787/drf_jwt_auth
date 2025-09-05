from django.urls import path
from .views import login_view, refresh_view, protected_view

urlpatterns = [
    path('auth/login/', login_view, name='login'),
    path('auth/refresh/', refresh_view, name='refresh'),
    path('protected/', protected_view, name='protected'),
]
