# api_core/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('locations/', views.location_matrix_view, name='location_matrix'),
    path('auth/register/', views.account_registration_gateway, name='api_register'),
    path('auth/verify-token/', views.verify_email_token_endpoint, name='api_verify_token'),
    path('auth/login/', views.secure_login_endpoint, name='api_login'),
]