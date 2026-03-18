"""
SAVtech Solutions — Multi-site URL Configuration
"""

from django.urls import path
from . import views

app_name = 'multisite'

urlpatterns = [
    path('centres/', views.centre_list_view, name='centre_list'),
    path('centres/<int:pk>/', views.centre_detail_view, name='centre_detail'),
    path('transfert/<int:demande_pk>/', views.initier_transfert_view, name='initier_transfert'),
    path('transfert/<int:pk>/reception/', views.confirmer_reception_transfert_view, name='confirmer_reception'),
]
