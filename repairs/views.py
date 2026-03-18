"""
SAVtech Solutions — Repair Request Views
CRUD for repair requests, file upload, technician assignment.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404
from django.conf import settings
from django.utils import timezone

from .models import DemandeReparation, PieceJointe
from .forms import (
    DemandeReparationForm,
    DemandeDevisForm,
    AffectationTechnicienForm,
    PieceJointeForm,
)
from accounts.decorators import role_required, admin_required, admin_or_technicien_required
from audit.models import JournalAudit


# ─── Create Repair Request ────────────────────────────────────────────────────

@login_required
def create_demande_view(request):
    """
    Create a new repair request.
    - Client creates for themselves
    - Admin/Receptionist can create on behalf of a client
    """
    if request.method == 'POST':
        form = DemandeReparationForm(request.POST)
        file_form = PieceJointeForm(request.POST, request.FILES)

        if form.is_valid():
            demande = form.save(commit=False)

            # If client, they are the client
            if request.user.is_client:
                demande.client = request.user
            else:
                # Admin/tech creating on behalf of client
                client_id = request.POST.get('client_id')
                if client_id:
                    from accounts.models import Utilisateur
                    demande.client = get_object_or_404(Utilisateur, pk=client_id, role='client')
                else:
                    messages.error(request, "Veuillez sélectionner un client.")
                    return render(request, 'repairs/create_demande.html', {
                        'form': form, 'file_form': file_form,
                    })

            # Set the center if user has one
            if request.user.site:
                demande.centre = request.user.site

            demande.save()

            # Handle file uploads (multiple files)
            files = request.FILES.getlist('fichier')
            for f in files:
                PieceJointe.objects.create(
                    demande=demande,
                    fichier=f,
                )

            # Audit log
            JournalAudit.log(
                request,
                action='creation_demande',
                details=f"Nouvelle demande créée : {demande.numero_ticket}",
                table_ciblee='demande_reparation',
                objet_id=demande.pk,
            )

            # TODO: Person 2 — Send notification email to client & admin
            # send_notification(demande, 'creation')

            messages.success(
                request,
                f"Demande de réparation créée avec succès ! "
                f"Numéro de ticket : {demande.numero_ticket}"
            )
            return redirect('repairs:detail_demande', pk=demande.pk)
    else:
        form = DemandeReparationForm()
        file_form = PieceJointeForm()

    return render(request, 'repairs/create_demande.html', {
        'form': form,
        'file_form': file_form,
    })


# ─── Detail View ──────────────────────────────────────────────────────────────

@login_required
def detail_demande_view(request, pk):
    """View repair request details."""
    demande = get_object_or_404(DemandeReparation, pk=pk)

    # Access control: client can only see their own
    if request.user.is_client and demande.client != request.user:
        messages.error(request, "Accès refusé.")
        return redirect('repairs:client_list')

    pieces_jointes = demande.pieces_jointes.all()
    devis_form = DemandeDevisForm(instance=demande)
    assign_form = AffectationTechnicienForm()

    return render(request, 'repairs/detail_demande.html', {
        'demande': demande,
        'pieces_jointes': pieces_jointes,
        'devis_form': devis_form,
        'assign_form': assign_form,
    })


# ─── Edit Request ─────────────────────────────────────────────────────────────

@login_required
def edit_demande_view(request, pk):
    """Edit a repair request (admin/tech only, or client if still 'Recu')."""
    demande = get_object_or_404(DemandeReparation, pk=pk)

    # Clients can only edit if status is still 'Recu'
    if request.user.is_client:
        if demande.client != request.user or demande.statut != DemandeReparation.RECU:
            messages.error(request, "Vous ne pouvez plus modifier cette demande.")
            return redirect('repairs:detail_demande', pk=pk)

    if request.method == 'POST':
        form = DemandeReparationForm(request.POST, instance=demande)
        if form.is_valid():
            form.save()

            # Handle new file uploads
            files = request.FILES.getlist('fichier')
            for f in files:
                PieceJointe.objects.create(demande=demande, fichier=f)

            JournalAudit.log(
                request,
                action='modification_demande',
                details=f"Demande {demande.numero_ticket} modifiée",
                table_ciblee='demande_reparation',
                objet_id=demande.pk,
            )

            messages.success(request, "Demande mise à jour avec succès.")
            return redirect('repairs:detail_demande', pk=pk)
    else:
        form = DemandeReparationForm(instance=demande)

    return render(request, 'repairs/edit_demande.html', {
        'form': form,
        'demande': demande,
        'file_form': PieceJointeForm(),
    })


# ─── Assign Technician ────────────────────────────────────────────────────────

@admin_required
def assign_technicien_view(request, pk):
    """Admin assigns a technician to a repair request."""
    demande = get_object_or_404(DemandeReparation, pk=pk)

    if request.method == 'POST':
        form = AffectationTechnicienForm(request.POST)
        if form.is_valid():
            demande.technicien = form.cleaned_data['technicien']
            if demande.statut == DemandeReparation.RECU:
                demande.statut = DemandeReparation.EN_COURS
            demande.save()

            JournalAudit.log(
                request,
                action='affectation_technicien',
                details=f"Technicien {demande.technicien.nom_complet} "
                        f"affecté à {demande.numero_ticket}",
                table_ciblee='demande_reparation',
                objet_id=demande.pk,
            )

            # TODO: Person 2 — Send notification to assigned technician
            # send_notification(demande, 'assignation')

            messages.success(
                request,
                f"Technicien {demande.technicien.nom_complet} "
                f"assigné à la demande {demande.numero_ticket}."
            )

    return redirect('repairs:detail_demande', pk=pk)


# ─── Set Quote (Devis) ────────────────────────────────────────────────────────

@admin_or_technicien_required
def set_devis_view(request, pk):
    """Admin/tech sets the quote amount for a repair."""
    demande = get_object_or_404(DemandeReparation, pk=pk)

    if request.method == 'POST':
        form = DemandeDevisForm(request.POST, instance=demande)
        if form.is_valid():
            form.save()
            messages.success(request, "Devis mis à jour avec succès.")

    return redirect('repairs:detail_demande', pk=pk)


# ─── Download Attachment ──────────────────────────────────────────────────────

@login_required
def download_attachment_view(request, pk):
    """Securely serve a file attachment."""
    piece = get_object_or_404(PieceJointe, pk=pk)
    demande = piece.demande

    # Access control
    if request.user.is_client and demande.client != request.user:
        raise Http404

    try:
        return FileResponse(
            open(piece.fichier.path, 'rb'),
            as_attachment=True,
            filename=piece.nom_original,
        )
    except FileNotFoundError:
        raise Http404("Fichier introuvable.")


# ─── Delete Attachment ─────────────────────────────────────────────────────────

@login_required
def delete_attachment_view(request, pk):
    """Delete a file attachment."""
    piece = get_object_or_404(PieceJointe, pk=pk)
    demande = piece.demande

    # Only admin or the client (if status is Recu) can delete
    if request.user.is_client and (demande.client != request.user or demande.statut != DemandeReparation.RECU):
        messages.error(request, "Vous ne pouvez pas supprimer ce fichier.")
        return redirect('repairs:detail_demande', pk=demande.pk)

    if request.method == 'POST':
        piece.fichier.delete()  # Delete the file from disk
        piece.delete()
        messages.success(request, "Fichier supprimé.")

    return redirect('repairs:detail_demande', pk=demande.pk)


# ─── List Views ────────────────────────────────────────────────────────────────

@role_required('client')
def client_list_view(request):
    """Client sees their own repair requests."""
    demandes = DemandeReparation.objects.filter(client=request.user)
    return render(request, 'repairs/client_list.html', {'demandes': demandes})


@role_required('technicien')
def technicien_list_view(request):
    """Technician sees repairs assigned to them."""
    demandes = DemandeReparation.objects.filter(technicien=request.user)
    return render(request, 'repairs/technicien_list.html', {'demandes': demandes})


@admin_required
def admin_list_view(request):
    """Admin sees all repair requests with filters."""
    demandes = DemandeReparation.objects.all()

    # Filters
    statut = request.GET.get('statut', '')
    if statut:
        demandes = demandes.filter(statut=statut)

    technicien_id = request.GET.get('technicien', '')
    if technicien_id:
        demandes = demandes.filter(technicien_id=technicien_id)

    search = request.GET.get('search', '')
    if search:
        demandes = demandes.filter(numero_ticket__icontains=search)

    return render(request, 'repairs/admin_list.html', {
        'demandes': demandes,
        'current_statut': statut,
        'current_search': search,
    })
