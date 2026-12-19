import json
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from bookings.models import Booking
from dashboard.stats import parse_range, summarize
from reviews.models import Review
from .logic import chat_reply, generate_insights


@require_POST
def chat(request):
    try:
        body = json.loads(request.body or "{}")
    except ValueError:
        return JsonResponse({"error": "Invalid request"}, status=400)
    message = str(body.get("message", "")).strip()[:500]
    if not message:
        return JsonResponse({"error": "Empty message"}, status=400)
    reply, used_ai = chat_reply(message, body.get("history", []), request.user)
    return JsonResponse({"reply": reply, "ai": used_ai})


@login_required
@require_POST
def insights(request):
    u = request.user
    if u.role == "admin":
        start, end = parse_range(request)
        bookings = Booking.objects.all()
        if start and end:
            bookings = bookings.filter(created_at__date__range=(start, end))
        audience = "admin"
    elif u.role == "provider":
        bookings, audience = Booking.objects.filter(service__provider=u.provider_profile), "provider"
    else:
        raise PermissionDenied
    stats = summarize(bookings, Review.objects.filter(booking__in=bookings, is_hidden=False))
    lines, used_ai = generate_insights(stats, audience)
    return JsonResponse({"insights": lines, "ai": used_ai})
