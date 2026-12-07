from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .forms import PickupRequestForm
from .models import PickupRequest
from .roles import collector_required


@login_required
def request_pickup(request):
    if request.method == 'POST':
        form = PickupRequestForm(request.POST)
        if form.is_valid():
            pickup = form.save(commit=False)
            pickup.resident = request.user  # set the owner ourselves
            pickup.save()
            messages.success(request, "Your pickup request has been submitted.")
            return redirect('my_requests')
    else:
        form = PickupRequestForm()
    return render(request, 'pickups/request_form.html', {'form': form})


@login_required
def my_requests(request):
    pickups = PickupRequest.objects.filter(resident=request.user).order_by('-created_at')
    return render(request, 'pickups/my_requests.html', {'pickups': pickups})

@login_required
@collector_required
def collector_dashboard(request):
    pickups = PickupRequest.objects.filter(
        collector=request.user, status='assigned'
    ).order_by('preferred_date')
    return render(request, 'pickups/collector_dashboard.html', {'pickups': pickups})


@login_required
@collector_required
@require_POST
def mark_completed(request, pk):
    pickup = get_object_or_404(PickupRequest, pk=pk, collector=request.user)
    if pickup.status != 'assigned':
        messages.warning(request, "Only assigned pickups can be marked as completed.")
        return redirect('collector_dashboard')
    pickup.status = 'completed'
    pickup.save()
    messages.success(request, "Pickup marked as completed.")
    return redirect('collector_dashboard')