"""All AI features. Each uses Gemini when GEMINI_API_KEY is set, otherwise a built-in fallback."""
import json
import re
from django.db.models import Q
from bookings.models import Booking
from services.models import Category, ProviderProfile, Service
from services.utils import with_ratings
from . import gemini

# ---------------------------------------------------------------- smart search
STOP = set("""a an the i me my we need want find looking look for in near at to get someone who can please with and of
under below less than within upto up rated top best cheap cheapest affordable good service services repair help book
around rs rupees inr stars star plus is are any some""".split())
SYN = {
    "electrical": {"fan", "wiring", "electrician", "electric", "light", "lights", "switch", "mcb", "inverter"},
    "plumbing": {"plumber", "tap", "leak", "leakage", "geyser", "pipe", "toilet", "drain"},
    "cleaning": {"clean", "cleaning", "maid", "sanitize", "sanitise", "dusting"},
    "appliance-repair": {"ac", "fridge", "refrigerator", "washing", "machine", "microwave", "tv", "appliance"},
    "tutoring": {"tutor", "teacher", "maths", "math", "coaching", "tuition", "exam"},
    "home-repair": {"paint", "painting", "carpenter", "furniture", "carpentry", "door"},
}


def _known_cities():
    cities = set(Service.objects.values_list("location", flat=True)) | set(ProviderProfile.objects.values_list("city", flat=True))
    return {c.strip() for c in cities if c and c.strip()}


def parse_search(q):
    """Turn a natural-language query into filters. Returns dict with chips for display."""
    slugs = dict(Category.objects.values_list("slug", "name"))
    parsed = None
    if gemini.is_configured():
        data = gemini.generate_json(
            f'Convert this search for local services into JSON with keys: keywords (list of short strings, may be empty), '
            f'category (one of {list(slugs)} or null), city (string or null), max_price (number or null), '
            f'min_rating (number or null). Query: "{q}"')
        if isinstance(data, dict):
            def num(v):
                try:
                    return float(v) if v is not None else None
                except (TypeError, ValueError):
                    return None
            kws = data.get("keywords") if isinstance(data.get("keywords"), list) else []
            parsed = {"keywords": [str(k) for k in kws][:5], "category": data.get("category") if data.get("category") in slugs else None,
                      "city": data.get("city") or None, "max_price": num(data.get("max_price")),
                      "min_rating": num(data.get("min_rating")), "ai": True}
    if not parsed:
        low = q.lower()
        tokens = re.findall(r"[a-z0-9]+", low)
        mp = re.search(r"(?:under|below|less than|within|upto|up to|max|<)\s*(?:₹|rs\.?|inr)?\s*(\d+)", low)
        mr = re.search(r"(\d(?:\.\d)?)\s*\+?\s*stars?", low)
        cat = next((s for s, words in SYN.items() if s in slugs and words & set(tokens)), None)
        city = next((c for c in _known_cities() if c.lower() in low), None)
        min_rating = float(mr.group(1)) if mr else (4.0 if re.search(r"top rated|best rated|highly rated", low) else None)
        used = set(tokens) & set().union(*SYN.values()) if cat else set()
        kws = [] if cat else [t for t in tokens if t not in STOP and not t.isdigit() and not (city and t in city.lower().split())]
        parsed = {"keywords": kws[:5], "category": cat, "city": city, "max_price": float(mp.group(1)) if mp else None,
                  "min_rating": min_rating, "ai": False}
    chips = []
    if parsed["category"]:
        chips.append(slugs.get(parsed["category"], parsed["category"]))
    chips += parsed["keywords"]
    if parsed["city"]:
        chips.append(f"in {parsed['city']}")
    if parsed["max_price"]:
        chips.append(f"under ₹{int(parsed['max_price'])}")
    if parsed["min_rating"]:
        chips.append(f"{parsed['min_rating']:g}★+")
    parsed["chips"] = chips
    return parsed


def apply_search(qs, p):
    """qs must already be annotated with with_ratings()."""
    if p["category"]:
        qs = qs.filter(category__slug=p["category"])
    if p["city"]:
        qs = qs.filter(Q(location__icontains=p["city"]) | Q(provider__city__icontains=p["city"]))
    if p["max_price"]:
        qs = qs.filter(price__lte=p["max_price"])
    if p["min_rating"]:
        qs = qs.filter(avg_rating__gte=p["min_rating"])
    if p["keywords"]:
        cond = Q()
        for k in p["keywords"]:
            cond |= Q(title__icontains=k) | Q(description__icontains=k) | Q(category__name__icontains=k) | Q(provider__business_name__icontains=k)
        qs = qs.filter(cond)
    return qs


# ---------------------------------------------------------------- chatbot
def _fallback_chat(message):
    low = message.lower()
    if re.search(r"\b(hi|hello|hey|namaste)\b", low) and len(low) < 25:
        return "Hi! I'm the ServiCon assistant. Tell me what you need (e.g. “fan repair in Bareilly under 500”) and I'll find options."
    if re.search(r"how.*book|booking process|how does", low):
        return ("Booking takes 3 steps:\n1. Find a service and open it.\n2. Click “Book this service”, choose a date and add your address.\n"
                "3. Track it under My bookings — the provider accepts, starts and completes the job. You can review it afterwards.")
    if "cancel" in low:
        return "You can cancel a booking from My bookings while it's still Pending or Accepted. Once the job is in progress it can't be cancelled."
    if re.search(r"pay|refund", low):
        return "Prices shown are starting prices. You settle the final amount directly with the provider after the job."
    p = parse_search(message)
    qs = apply_search(with_ratings(Service.objects.filter(is_available=True).select_related("provider", "category")), p)
    results = list(qs.order_by("-avg_rating", "price")[:3]) if (p["chips"]) else []
    if results:
        lines = [f"• {s.title} by {s.provider.business_name} — ₹{int(s.price)} [#{s.pk}]" for s in results]
        return "Here are some good matches:\n" + "\n".join(lines)
    cats = ", ".join(Category.objects.values_list("name", flat=True))
    return f"I couldn't find an exact match. We currently offer: {cats}. Try describing the job, your city or budget."


def chat_reply(message, history, user):
    top = with_ratings(Service.objects.filter(is_available=True).select_related("provider", "category")).order_by("-avg_rating")[:30]
    catalog = "\n".join(
        f"- [#{s.pk}] {s.title} ({s.category.name}) by {s.provider.business_name}, {s.location}, from ₹{int(s.price)}, "
        f"rating {round(s.avg_rating, 1) if s.avg_rating else 'new'}" for s in top)
    system = ("You are ServiCon's helpful assistant for a local service booking site in India. Be concise (under 90 words). "
              "Only recommend services from the catalog and cite them as [#id]. To book: open service → Book this service → "
              "choose date and address → track under My bookings. If something isn't in the catalog, say so.")
    convo = "\n".join(f"{h.get('role', 'user')}: {str(h.get('text', ''))[:300]}" for h in (history or [])[-6:])
    who = f"The user is logged in as a {user.role}." if user.is_authenticated else "The user is not logged in."
    text = gemini.generate(f"{who}\nCatalog:\n{catalog}\n\nConversation:\n{convo}\nuser: {message}\nassistant:", system)
    return (text, True) if text else (_fallback_chat(message), False)


# ---------------------------------------------------------------- recommendations
def recommend_for(user, limit=6):
    qs = with_ratings(Service.objects.filter(is_available=True).select_related("provider", "category"))[:200]
    cat_counts, booked = {}, set()
    if user.is_authenticated:
        for cid, sid in Booking.objects.filter(customer=user).values_list("service__category_id", "service_id"):
            cat_counts[cid] = cat_counts.get(cid, 0) + 1
            booked.add(sid)
    city = (user.city or "").lower() if user.is_authenticated else ""
    scored = []
    for s in qs:
        rating, score, reasons = s.avg_rating or 0, 0.0, []
        score += rating * 2 + min(s.review_count, 5) * 0.4
        if cat_counts.get(s.category_id):
            score += 3 + cat_counts[s.category_id]
            reasons.append(f"You've booked {s.category.name} before")
        if city and city in f"{s.location} {s.provider.city}".lower():
            score += 3
            reasons.append(f"Serves {user.city}")
        if rating >= 4.5 and s.review_count:
            reasons.append(f"Rated {rating:.1f}★ by customers")
        if s.provider.is_verified:
            score += 1.5
            reasons.append("Verified provider")
        s.reason = " · ".join(reasons[:2]) or "Popular on ServiCon"
        scored.append((score, s))
    scored.sort(key=lambda t: -t[0])
    picks = [s for _, s in scored[:limit]]
    if picks and gemini.is_configured():
        items = [{"id": s.pk, "title": s.title, "provider": s.provider.business_name, "facts": s.reason} for s in picks]
        data = gemini.generate_json("Write a friendly one-sentence (max 14 words) reason for each recommendation. "
                                    f"Return JSON mapping id to sentence. Items: {json.dumps(items)}")
        if isinstance(data, dict):
            for s in picks:
                if data.get(str(s.pk)):
                    s.reason = str(data[str(s.pk)])
    return picks


# ---------------------------------------------------------------- sentiment
POS = set("excellent great good amazing awesome friendly professional prompt punctual quick fast clean helpful polite perfect "
          "recommend recommended happy satisfied love loved best neat skilled affordable reliable honest superb wonderful".split())
NEG = set("bad poor late delay delayed rude terrible worst awful unprofessional dirty overpriced expensive broken damaged "
          "disappointed disappointing unhappy waste never again cheated careless slow messy angry unsatisfied".split())


def lexicon_sentiment(text, rating=None):
    toks = re.findall(r"[a-z']+", (text or "").lower())
    pos, neg = sum(t in POS for t in toks), sum(t in NEG for t in toks)
    score = (pos - neg) / max(1, pos + neg) if (pos or neg) else 0.0
    if rating:
        r = (rating - 3) / 2
        score = 0.6 * score + 0.4 * r if (pos or neg) else r
    label = "positive" if score > 0.25 else "negative" if score < -0.25 else "neutral"
    return label, round(score, 2)


def analyze_sentiment(text, rating=None):
    if text and text.strip() and gemini.is_configured():
        data = gemini.generate_json('Classify the sentiment of this service review. Return JSON: {"sentiment": '
                                    f'"positive|neutral|negative", "score": number from -1 to 1}}. Review: "{text[:800]}"')
        if isinstance(data, dict) and data.get("sentiment") in ("positive", "neutral", "negative"):
            try:
                return data["sentiment"], round(max(-1, min(1, float(data.get("score", 0)))), 2)
            except (TypeError, ValueError):
                pass
    return lexicon_sentiment(text, rating)


# ---------------------------------------------------------------- insights
def fallback_insights(s):
    t = s["total"]
    if not t:
        return ["No bookings in this period yet — insights will appear once bookings come in."]
    st = s["status"]
    out = [f"{st['completed']} of {t} bookings were completed ({st['completed'] / t:.0%}), earning ₹{s['revenue']:,.0f}."]
    if s["by_category"]:
        top = s["by_category"][0]
        out.append(f"{top['name']} is the busiest category with {top['n']} bookings ({top['n'] / t:.0%} of demand).")
    lost = st["cancelled"] + st["rejected"]
    out.append(f"{lost} bookings ({lost / t:.0%}) were cancelled or rejected" + (" — higher than ideal; review provider responsiveness." if lost / t > 0.2 else " — a healthy rate."))
    if st["pending"]:
        out.append(f"{st['pending']} requests are still pending; quick responses raise conversion.")
    sent = s["sentiment"]
    n = sum(sent.values())
    if n:
        out.append(f"Customer sentiment: {sent['positive'] / n:.0%} positive, {sent['negative'] / n:.0%} negative across {n} reviews"
                   + (f" (avg rating {s['avg_rating']}★)." if s["avg_rating"] else "."))
    if len(s["monthly"]) >= 2:
        a, b = s["monthly"][-2]["n"], s["monthly"][-1]["n"]
        out.append(f"Bookings in {s['monthly'][-1]['label']}: {b} vs {a} the month before ({'up' if b > a else 'down' if b < a else 'flat'}).")
    return out


def generate_insights(stats, audience="admin"):
    text = gemini.generate(
        f"You are a business analyst. Given these booking statistics for a local services marketplace ({audience} view), write 4-5 "
        f"concise, specific insights and one recommended action. Plain text, one per line, each starting with '- '.\n{json.dumps(stats)}")
    if text:
        lines = [re.sub(r"^[-•*]\s*", "", l).strip() for l in text.splitlines() if l.strip()]
        if lines:
            return lines[:6], True
    return fallback_insights(stats), False
