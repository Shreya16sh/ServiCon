from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from accounts.decorators import customer_required

from bookings.models import Booking
from .forms import ReviewForm


@customer_required
def review_create(request, booking_id):
    booking = get_object_or_404(Booking.objects.select_related("service"), pk=booking_id, customer=request.user)
    if booking.status != Booking.COMPLETED:
        messages.error(request, "You can review a booking once it's completed.")
        return redirect("bookings:detail", pk=booking.pk)
    if hasattr(booking, "review"):
        messages.info(request, "You've already reviewed this booking.")
        return redirect("bookings:detail", pk=booking.pk)
    form = ReviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        r = form.save(commit=False)
        r.booking = booking
        r.save()
        messages.success(request, "Thanks for your review!")
        return redirect("services:detail", pk=booking.service_id)
    return render(request, "reviews/form.html", {"form": form, "booking": booking})
