from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from accounts.decorators import customer_required, provider_required
from services.models import Service
from .forms import BookingForm
from .models import Booking

STEPS = [("pending", "Requested"), ("accepted", "Accepted"), ("in_progress", "In progress"), ("completed", "Completed")]


@customer_required
def booking_create(request, service_id):
    service = get_object_or_404(Service.objects.select_related("provider", "category"), pk=service_id, is_available=True)
    form = BookingForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        b = form.save(commit=False)
        b.customer, b.service, b.price = request.user, service, service.price
        b.save()
        messages.success(request, "Booking requested. You'll see updates here once the provider responds.")
        return redirect("bookings:detail", pk=b.pk)
    return render(request, "bookings/form.html", {"form": form, "service": service})


@login_required
def booking_detail(request, pk):
    b = get_object_or_404(Booking.objects.select_related("service__provider__user", "service__category", "customer"), pk=pk)
    u = request.user
    is_provider = b.service.provider.user_id == u.id
    if not (b.customer_id == u.id or is_provider or u.role == "admin"):
        raise PermissionDenied
    steps = None
    if b.status in dict(STEPS):
        idx = [k for k, _ in STEPS].index(b.status)
        steps = [{"label": l, "done": i <= idx, "current": i == idx} for i, (_, l) in enumerate(STEPS)]
    return render(request, "bookings/detail.html", {"b": b, "steps": steps, "is_provider": is_provider,
                                                    "is_customer": b.customer_id == u.id})


@customer_required
def my_bookings(request):
    status = request.GET.get("status", "")
    all_qs = Booking.objects.filter(customer=request.user).select_related("service__provider", "service__category")
    qs = all_qs.filter(status=status) if status else all_qs
    tabs = [("", "All", all_qs.count())] + [(k, l, all_qs.filter(status=k).count()) for k, l in Booking.STATUSES]
    return render(request, "bookings/my_bookings.html", {"bookings": qs, "tabs": tabs, "status": status})


@customer_required
@require_POST
def booking_cancel(request, pk):
    b = get_object_or_404(Booking, pk=pk, customer=request.user)
    if b.can_cancel:
        b.status = Booking.CANCELLED
        b.save(update_fields=["status", "updated_at"])
        messages.success(request, "Booking cancelled.")
    else:
        messages.error(request, "This booking can no longer be cancelled.")
    if request.POST.get("from") == "list":
        return redirect("bookings:mine")
    return redirect("bookings:detail", pk=pk)


@provider_required
def provider_requests(request):
    status = request.GET.get("status", "")
    all_qs = Booking.objects.filter(service__provider=request.user.provider_profile).select_related("customer", "service")
    qs = all_qs.filter(status=status) if status else all_qs
    tabs = [("", "All", all_qs.count())] + [(k, l, all_qs.filter(status=k).count()) for k, l in Booking.STATUSES]
    return render(request, "bookings/provider_requests.html", {"bookings": qs, "tabs": tabs, "status": status})


@provider_required
@require_POST
def provider_action(request, pk):
    b = get_object_or_404(Booking, pk=pk, service__provider=request.user.provider_profile)
    action = request.POST.get("action")
    rule = Booking.PROVIDER_ACTIONS.get(action)
    if rule and b.status == rule[0]:
        b.status = rule[1]
        b.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Booking #{b.pk} is now {b.get_status_display().lower()}.")
    else:
        messages.error(request, "That action isn't available for this booking.")
    origin = request.POST.get("from")
    if origin == "detail":
        return redirect("bookings:detail", pk=pk)
    if origin == "dashboard":
        return redirect("dashboard:provider")
    return redirect("bookings:requests")
