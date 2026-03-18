"""
SAVtech — Dashboard URLs (placeholder for Person 3)
"""

from django.urls import path
from django.shortcuts import render

app_name = 'dashboard'


def admin_dashboard_placeholder(request):
    """Placeholder dashboard — Person 3 (Ahmed) will implement."""
    return render(request, 'base.html')


urlpatterns = [
    path('', admin_dashboard_placeholder, name='admin_dashboard'),
]
