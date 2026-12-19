from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models import F, ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from accounts.decorators import provider_required
from ai.logic import apply_search, parse_search, recommend_for
from reviews.models import Review
from .forms import ProviderProfileForm, ServiceForm
from .models import Category, ProviderProfile, Service
from .utils import with_ratings

User = get_user_model()


def _live():
    return with_ratings(Service.objects.filter(is_available=True).select_related("provider", "category"))


def home(request):
    u = request.user
    ctx = {
        "categories": Category.objects.all(),
        "featured": _live()[:6],
        "recommended": recommend_for(u, 3) if u.is_authenticated and u.is_customer else [],
        "stats": {"providers": ProviderProfile.objects.count(), "services": Service.objects.filter(is_available=True).count(),
                  "customers": User.objects.filter(role="customer").count()},
    }
    return render(request, "home.html", ctx)


SORTS = {"rating": [F("avg_rating").desc(nulls_last=True), "price"], "price_low": ["price"], "price_high": ["-price"], "new": ["-created_at"]}


def service_list(request):
    qs = _live()
    q, cat, city = request.GET.get("q", "").strip(), request.GET.get("category", ""), request.GET.get("city", "").strip()
    sort, smart = request.GET.get("sort", "new"), request.GET.get("smart") == "1"
    parsed = None
    if q and smart:
        parsed = parse_search(q)
        qs = apply_search(qs, parsed)
    elif q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(category__name__icontains=q) | Q(provider__business_name__icontains=q))
    if cat:
        qs = qs.filter(category__slug=cat)
    if city:
        qs = qs.filter(location__icontains=city)
    qs = qs.order_by(*SORTS.get(sort, SORTS["new"]))
    page = Paginator(qs, 9).get_page(request.GET.get("page"))
    params = request.GET.copy(); params.pop("page", None)
    return render(request, "services/list.html", {"page": page, "categories": Category.objects.all(), "q": q, "cat": cat, "city": city,
                                                  "sort": sort, "smart": smart, "parsed": parsed, "querystring": params.urlencode()})


def service_detail(request, pk):
    service = get_object_or_404(with_ratings(Service.objects.select_related("provider__user", "category")), pk=pk)
    reviews = Review.objects.filter(booking__service=service, is_hidden=False).select_related("booking__customer")
    related = _live().filter(category=service.category).exclude(pk=pk)[:3]
    return render(request, "services/detail.html", {"service": service, "reviews": reviews[:20], "related": related})


# ---------- provider CRUD ----------
@provider_required
def my_services(request):
    profile = request.user.provider_profile
    return render(request, "services/my_services.html", {"profile": profile, "services": profile.services.select_related("category")})


@provider_required
def service_create(request):
    form = ServiceForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        service = form.save(commit=False)
        service.provider = request.user.provider_profile
        service.save()
        messages.success(request, "Service added.")
        return redirect("services:my_services")
    return render(request, "services/service_form.html", {"form": form, "title": "Add a service"})


@provider_required
def service_update(request, pk):
    service = get_object_or_404(Service, pk=pk, provider=request.user.provider_profile)
    form = ServiceForm(request.POST or None, instance=service)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Service updated.")
        return redirect("services:my_services")
    return render(request, "services/service_form.html", {"form": form, "title": "Edit service"})


@provider_required
def service_delete(request, pk):
    service = get_object_or_404(Service, pk=pk, provider=request.user.provider_profile)
    if request.method == "POST":
        try:
            service.delete()
            messages.success(request, "Service deleted.")
        except ProtectedError:
            messages.error(request, "This service has bookings, so it can't be deleted. Pause it instead by editing it.")
        return redirect("services:my_services")
    return render(request, "services/confirm_delete.html", {"service": service})


@provider_required
def provider_profile_edit(request):
    form = ProviderProfileForm(request.POST or None, instance=request.user.provider_profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile saved.")
        return redirect("dashboard:provider")
    return render(request, "services/service_form.html", {"form": form, "title": "Your professional profile", "cancel_url": "/dashboard/provider/"})
