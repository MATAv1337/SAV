"""
SAVtech Solutions — Multi-site Views
Centre management and inter-site transfer handling.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone

from .models import CentreReparation, TransfertInterSite
from repairs.models import DemandeReparation
from accounts.decorators import admin_required
from audit.models import JournalAudit


@admin_required
def centre_list_view(request):
    """List all repair centers."""
    centres = CentreReparation.objects.filter(actif=True)
    return render(request, 'multisite/centre_list.html', {'centres': centres})


@admin_required
def centre_detail_view(request, pk):
    """Detail view for a repair center."""
    centre = get_object_or_404(CentreReparation, pk=pk)
    techniciens = centre.utilisateurs.filter(role='technicien', actif=True)
    demandes = centre.demandes.all()[:20]
    transferts_entrants = centre.transferts_entrants.all()[:10]
    transferts_sortants = centre.transferts_sortants.all()[:10]

    return render(request, 'multisite/centre_detail.html', {
        'centre': centre,
        'techniciens': techniciens,
        'demandes': demandes,
        'transferts_entrants': transferts_entrants,
        'transferts_sortants': transferts_sortants,
    })


@admin_required
def initier_transfert_view(request, demande_pk):
    """Initiate an inter-site transfer for a repair request."""
    demande = get_object_or_404(DemandeReparation, pk=demande_pk)

    if request.method == 'POST':
        centre_dest_id = request.POST.get('centre_destination')
        motif = request.POST.get('motif', '')

        if not centre_dest_id or not motif:
            messages.error(request, "Veuillez remplir tous les champs.")
            return redirect('repairs:detail_demande', pk=demande_pk)

        centre_dest = get_object_or_404(CentreReparation, pk=centre_dest_id)

        if demande.centre and demande.centre == centre_dest:
            messages.error(request, "Le centre de destination est le même que l'origine.")
            return redirect('repairs:detail_demande', pk=demande_pk)

        transfert = TransfertInterSite.objects.create(
            demande=demande,
            centre_origine=demande.centre or CentreReparation.objects.first(),
            centre_destination=centre_dest,
            motif=motif,
            initie_par=request.user,
        )

        # Update the repair's center
        demande.centre = centre_dest
        demande.technicien = None  # Unassign technician on transfer
        demande.save(update_fields=['centre', 'technicien'])

        JournalAudit.log(
            request,
            action='transfert_site',
            details=f"Transfert {demande.numero_ticket} → {centre_dest.code}. Motif: {motif}",
            table_ciblee='transfert_inter_site',
            objet_id=transfert.pk,
        )

        messages.success(
            request,
            f"Demande {demande.numero_ticket} transférée vers {centre_dest.nom}."
        )

    return redirect('repairs:detail_demande', pk=demande_pk)


@admin_required
def confirmer_reception_transfert_view(request, pk):
    """Confirm reception of an inter-site transfer."""
    transfert = get_object_or_404(TransfertInterSite, pk=pk)

    if request.method == 'POST':
        transfert.statut = 'recu'
        transfert.date_reception = timezone.now()
        transfert.save(update_fields=['statut', 'date_reception'])

        messages.success(
            request,
            f"Réception du transfert {transfert.demande.numero_ticket} confirmée."
        )

    return redirect('multisite:centre_detail', pk=transfert.centre_destination.pk)
