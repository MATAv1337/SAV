"""
SAVtech Solutions — Account URL Configuration
"""

from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # ─── Authentication ────────────────────────────────────────────────
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('redirect/', views.role_redirect_view, name='role_redirect'),

    # ─── Client Registration ──────────────────────────────────────────
    path('register/', views.register_view, name='register'),
    path('verify-email/<uuid:token>/', views.verify_email_view, name='verify_email'),

    # ─── Password Reset ───────────────────────────────────────────────
    path('password-reset/', views.password_reset_request_view, name='password_reset_request'),
    path('password-reset/<uuid:token>/', views.password_reset_confirm_view, name='password_reset_confirm'),

    # ─── Profile ──────────────────────────────────────────────────────
    path('profile/', views.profile_view, name='profile'),

    # ─── Admin User Management ────────────────────────────────────────
    path('admin/users/', views.admin_user_list_view, name='admin_user_list'),
    path('admin/users/create/', views.admin_create_user_view, name='admin_create_user'),

    # ─── Access Denied ────────────────────────────────────────────────
    path('access-denied/', views.access_denied_view, name='access_denied'),
]
