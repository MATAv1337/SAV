"""
SAVtech Solutions — Repair Request URL Configuration
"""

from django.urls import path
from . import views

app_name = 'repairs'

urlpatterns = [
    # ─── Create ────────────────────────────────────────────────────────
    path('create/', views.create_demande_view, name='create_demande'),

    # ─── Detail / Edit ────────────────────────────────────────────────
    path('<int:pk>/', views.detail_demande_view, name='detail_demande'),
    path('<int:pk>/edit/', views.edit_demande_view, name='edit_demande'),

    # ─── Technician Assignment (Admin only) ───────────────────────────
    path('<int:pk>/assign/', views.assign_technicien_view, name='assign_technicien'),

    # ─── Quote / Devis ────────────────────────────────────────────────
    path('<int:pk>/devis/', views.set_devis_view, name='set_devis'),

    # ─── File Attachments ─────────────────────────────────────────────
    path('attachment/<int:pk>/download/', views.download_attachment_view, name='download_attachment'),
    path('attachment/<int:pk>/delete/', views.delete_attachment_view, name='delete_attachment'),

    # ─── List Views (by role) ─────────────────────────────────────────
    path('client/mes-demandes/', views.client_list_view, name='client_list'),
    path('technicien/interventions/', views.technicien_list_view, name='technicien_list'),
    path('admin/demandes/', views.admin_list_view, name='admin_list'),
]
