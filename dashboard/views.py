import csv
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Count, F, Q, Sum, ProtectedError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from accounts.decorators import customer_required, provider_required, role_required
from ai.logic import recommend_for
from bookings.models import Booking
from reviews.models import Review
from services.models import Category, ProviderProfile, Service
from .forms import CategoryForm
from .stats import chart_payload, daily, parse_range, summarize

User = get_user_model()
admin_required = role_required("admin")


@customer_required
def customer_dashboard(request):
    qs = Booking.objects.filter(customer=request.user).select_related("service__provider", "service__category")
    counts = {k: qs.filter(status=k).count() for k, _ in Booking.STATUSES}
    ctx = {
        "counts": counts, "active_total": counts["pending"] + counts["accepted"] + counts["in_progress"],
        "active": qs.filter(status__in=["pending", "accepted", "in_progress"]).order_by("scheduled_for")[:5],
        "to_review": qs.filter(status="completed", review__isnull=True)[:5],
        "recommended": recommend_for(request.user, 3), "total": qs.count(),
    }
    return render(request, "dashboard/customer.html", ctx)


@provider_required
def provider_dashboard(request):
    profile = request.user.provider_profile
    bookings = Booking.objects.filter(service__provider=profile)
    reviews = Review.objects.filter(booking__in=bookings, is_hidden=False)
    s = summarize(bookings, reviews)
    ctx = {
        "profile": profile, "s": s, "services_count": profile.services.count(),
        "pending": bookings.filter(status="pending").select_related("customer", "service")[:6],
        "recent_reviews": reviews.select_related("booking__service", "booking__customer")[:5],
        "chart": chart_payload(s),
    }
    return render(request, "dashboard/provider.html", ctx)


@admin_required
def admin_dashboard(request):
    bookings = Booking.objects.all()
    reviews = Review.objects.filter(is_hidden=False)
    s = summarize(bookings, reviews)
    ctx = {
        "s": s, "chart": chart_payload(s),
        "customers": User.objects.filter(role="customer").count(),
        "providers": ProviderProfile.objects.count(),
        "services": Service.objects.count(),
        "unverified": ProviderProfile.objects.filter(is_verified=False).count(),
        "recent": bookings.select_related("customer", "service")[:8],
    }
    return render(request, "dashboard/admin.html", ctx)


@admin_required
def reports(request):
    start, end = parse_range(request)
    bookings = Booking.objects.filter(created_at__date__range=(start, end))
    if request.GET.get("export") == "csv":
        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = f'attachment; filename="servicon-bookings-{start}-to-{end}.csv"'
        w = csv.writer(resp)
        w.writerow(["ID", "Created", "Scheduled", "Customer", "Provider", "Service", "Category", "Status", "Price"])
        for b in bookings.select_related("customer", "service__provider", "service__category"):
            w.writerow([b.pk, b.created_at.date(), b.scheduled_for.strftime("%Y-%m-%d %H:%M"), b.customer.username,
                        b.service.provider.business_name, b.service.title, b.service.category.name, b.status, b.price])
        return resp
    s = summarize(bookings, Review.objects.filter(booking__in=bookings, is_hidden=False))
    daily_rows = daily(bookings)
    done = Q(status="completed")
    ctx = {
        "start": start, "end": end, "s": s, "daily_rows": daily_rows, "chart": chart_payload(s, daily_rows),
        "cat_rows": bookings.order_by().values(name=F("service__category__name")).annotate(
            total=Count("id"), done=Count("id", filter=done), rev=Sum("price", filter=done)).order_by("-total"),
        "provider_rows": bookings.filter(done).order_by().values(name=F("service__provider__business_name")).annotate(
            n=Count("id"), rev=Sum("price")).order_by("-rev")[:10],
    }
    return render(request, "dashboard/reports.html", ctx)


# ---------- admin management ----------
@admin_required
def users(request):
    q, role = request.GET.get("q", "").strip(), request.GET.get("role", "")
    qs = User.objects.exclude(role="admin").order_by("-date_joined")
    if role:
        qs = qs.filter(role=role)
    if q:
        qs = qs.filter(Q(username__icontains=q) | Q(first_name__icontains=q) | Q(email__icontains=q) | Q(city__icontains=q))
    return render(request, "dashboard/users.html", {"users": qs[:100], "q": q, "role": role})


@admin_required
@require_POST
def user_toggle(request, pk):
    u = get_object_or_404(User, pk=pk)
    if u.role == "admin":
        messages.error(request, "Administrator accounts can't be changed here.")
    else:
        u.is_active = not u.is_active
        u.save(update_fields=["is_active"])
        messages.success(request, f"{u.display_name} {'activated' if u.is_active else 'deactivated'}.")
    return redirect("dashboard:users")


@admin_required
def providers(request):
    rows = ProviderProfile.objects.select_related("user").annotate(
        n_services=Count("services", distinct=True), n_bookings=Count("services__bookings", distinct=True))
    return render(request, "dashboard/providers.html", {"providers": rows})


@admin_required
@require_POST
def provider_verify(request, pk):
    p = get_object_or_404(ProviderProfile, pk=pk)
    p.is_verified = not p.is_verified
    p.save(update_fields=["is_verified"])
    messages.success(request, f"{p.business_name} is now {'verified' if p.is_verified else 'unverified'}.")
    return redirect("dashboard:providers")


@admin_required
def categories(request):
    return render(request, "dashboard/categories.html", {"categories": Category.objects.annotate(n=Count("services"))})


@admin_required
def category_form(request, pk=None):
    obj = get_object_or_404(Category, pk=pk) if pk else None
    form = CategoryForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Category saved.")
        return redirect("dashboard:categories")
    return render(request, "services/service_form.html", {"form": form, "title": "Edit category" if obj else "Add category",
                                                          "cancel_url": "/dashboard/categories/"})


@admin_required
@require_POST
def category_delete(request, pk):
    c = get_object_or_404(Category, pk=pk)
    try:
        c.delete()
        messages.success(request, "Category deleted.")
    except ProtectedError:
        messages.error(request, "This category has services, so it can't be deleted.")
    return redirect("dashboard:categories")


@admin_required
def all_bookings(request):
    status, q = request.GET.get("status", ""), request.GET.get("q", "").strip()
    qs = Booking.objects.select_related("customer", "service__provider")
    if status:
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(Q(customer__username__icontains=q) | Q(service__title__icontains=q) | Q(service__provider__business_name__icontains=q))
    return render(request, "dashboard/bookings.html", {"bookings": qs[:150], "status": status, "q": q, "statuses": Booking.STATUSES})


@admin_required
def all_reviews(request):
    qs = Review.objects.select_related("booking__service", "booking__customer")
    if request.GET.get("sentiment"):
        qs = qs.filter(sentiment=request.GET["sentiment"])
    return render(request, "dashboard/reviews.html", {"reviews": qs[:150], "sentiment": request.GET.get("sentiment", "")})


@admin_required
@require_POST
def review_toggle(request, pk):
    r = get_object_or_404(Review, pk=pk)
    r.is_hidden = not r.is_hidden
    r.save(update_fields=["is_hidden"])
    messages.success(request, "Review hidden from the site." if r.is_hidden else "Review is visible again.")
    return redirect("dashboard:reviews")
