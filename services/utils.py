from django.db.models import Avg, Count, Q


def with_ratings(qs):
    """Annotate services with avg_rating and review_count (hidden reviews excluded)."""
    ok = Q(bookings__review__is_hidden=False)
    return qs.annotate(avg_rating=Avg("bookings__review__rating", filter=ok),
                       review_count=Count("bookings__review", filter=ok))
