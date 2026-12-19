from datetime import date, timedelta
from django.db.models import Avg, Count, F, Sum
from django.db.models.functions import TruncDate, TruncMonth
from bookings.models import Booking

STATUS_COLORS = ["#f59e0b", "#0ea5e9", "#ef4444", "#4f46e5", "#10b981", "#9ca3af"]


def parse_range(request, default_days=180):
    def get(name):
        try:
            return date.fromisoformat(request.GET.get(name, ""))
        except ValueError:
            return None
    end = get("end") or date.today()
    start = get("start") or end - timedelta(days=default_days)
    return start, end


def summarize(bookings, reviews):
    status = {k: 0 for k, _ in Booking.STATUSES}
    for r in bookings.order_by().values("status").annotate(n=Count("id")):
        status[r["status"]] = r["n"]
    revenue = bookings.filter(status="completed").aggregate(t=Sum("price"))["t"] or 0
    by_cat = [{"name": r["c"], "n": r["n"]} for r in
              bookings.order_by().values(c=F("service__category__name")).annotate(n=Count("id")).order_by("-n")]
    monthly = [{"label": r["m"].strftime("%b %Y"), "n": r["n"]} for r in
               bookings.order_by().annotate(m=TruncMonth("created_at")).values("m").annotate(n=Count("id")).order_by("m")]
    avg = reviews.aggregate(a=Avg("rating"))["a"]
    return {"total": bookings.count(), "status": status, "revenue": float(revenue), "by_category": by_cat, "monthly": monthly,
            "sentiment": {s: reviews.filter(sentiment=s).count() for s in ("positive", "neutral", "negative")},
            "avg_rating": round(avg, 2) if avg else None, "review_count": reviews.count()}


def daily(bookings):
    return [{"label": r["d"].strftime("%d %b"), "n": r["n"]} for r in
            bookings.order_by().annotate(d=TruncDate("created_at")).values("d").annotate(n=Count("id")).order_by("d")]


def chart_payload(s, daily_rows=None):
    pack = lambda rows, key="n": {"labels": [r["name" if "name" in r else "label"] for r in rows], "values": [r[key] for r in rows]}
    payload = {
        "status": {"labels": [l for _, l in Booking.STATUSES], "values": [s["status"][k] for k, _ in Booking.STATUSES], "colors": STATUS_COLORS},
        "category": pack(s["by_category"][:8]),
        "monthly": pack(s["monthly"]),
        "sentiment": {"labels": ["Positive", "Neutral", "Negative"], "values": [s["sentiment"][k] for k in ("positive", "neutral", "negative")],
                      "colors": ["#10b981", "#9ca3af", "#ef4444"]},
    }
    if daily_rows is not None:
        payload["daily"] = pack(daily_rows)
    return payload
