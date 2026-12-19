import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from ai.logic import lexicon_sentiment
from bookings.models import Booking
from reviews.models import Review
from services.models import Category, ProviderProfile, Service

User = get_user_model()

CATEGORIES = [
    ("Electrical", "bi-lightning-charge", "Fans, wiring, switches and fixtures"),
    ("Plumbing", "bi-droplet", "Leaks, taps, geysers and pipelines"),
    ("Cleaning", "bi-stars", "Deep home and kitchen cleaning"),
    ("Appliance Repair", "bi-wrench-adjustable", "AC, fridge, washing machine"),
    ("Tutoring", "bi-mortarboard", "School and competitive exam tutors"),
    ("Home Repair", "bi-hammer", "Carpentry, painting and fixes"),
]
PROVIDERS = [
    ("sunil_electric", "Sunil", "Verma", "Verma Electricals", "Bareilly", 9, "Electrical",
     [("Ceiling fan repair & installation", "Same-day fan repair, regulator and capacitor replacement.", 349),
      ("Full-house wiring check", "Safety inspection of wiring, MCBs and earthing.", 799)]),
    ("anita_clean", "Anita", "Singh", "SparkleNest Cleaners", "Bareilly", 6, "Cleaning",
     [("Deep home cleaning (2BHK)", "Trained team, eco-safe chemicals, kitchen and bathroom included.", 2499)]),
    ("rakesh_plumb", "Rakesh", "Gupta", "FlowFix Plumbing", "Lucknow", 12, "Plumbing",
     [("Tap & leakage repair", "Fix leaking taps, pipes and flush tanks.", 299),
      ("Geyser installation", "Wall mounting, plumbing and testing.", 599)]),
    ("meera_tutor", "Meera", "Sharma", "Meera Maths Academy", "Bareilly", 8, "Tutoring",
     [("Class 9-12 Maths tutoring", "Concept-first teaching with weekly tests. Online or at home.", 500)]),
    ("imran_ac", "Imran", "Khan", "CoolCare Appliances", "Lucknow", 10, "Appliance Repair",
     [("AC service & gas refill", "Jet-wash service, leak check and gas top-up.", 699)]),
]


class Command(BaseCommand):
    help = "Create demo categories, accounts and services"

    def handle(self, *args, **opts):
        cats = {}
        for name, icon, desc in CATEGORIES:
            cats[name], _ = Category.objects.get_or_create(name=name, defaults={"icon": icon, "description": desc})
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@servicon.test", "Admin@123", first_name="Site", last_name="Admin")
        if not User.objects.filter(username="rahul").exists():
            User.objects.create_user("rahul", "rahul@servicon.test", "Demo@1234", first_name="Rahul", last_name="Mehta",
                                     role="customer", city="Bareilly", phone="9000000001")
        for uname, fn, ln, biz, city, exp, cat, services in PROVIDERS:
            user, created = User.objects.get_or_create(username=uname, defaults=dict(
                first_name=fn, last_name=ln, email=f"{uname}@servicon.test", role="provider", city=city, phone="9000000002"))
            if created:
                user.set_password("Demo@1234"); user.save()
            profile, _ = ProviderProfile.objects.get_or_create(user=user, defaults=dict(
                business_name=biz, city=city, experience_years=exp, is_verified=True,
                bio=f"{exp} years of trusted work in {city}."))
            for title, desc, price in services:
                Service.objects.get_or_create(provider=profile, title=title, defaults=dict(
                    category=cats[cat], description=desc, price=price, location=city))
        for uname, fn, ln, city in [("priya", "Priya", "Nair", "Bareilly"), ("amit", "Amit", "Joshi", "Lucknow"), ("sneha", "Sneha", "Rao", "Bareilly")]:
            if not User.objects.filter(username=uname).exists():
                User.objects.create_user(uname, f"{uname}@servicon.test", "Demo@1234", first_name=fn, last_name=ln, role="customer", city=city, phone="9000000003")
        self.seed_bookings()
        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        self.stdout.write("Admin: admin / Admin@123 | Customers: rahul, priya, amit, sneha / Demo@1234 | Provider: sunil_electric / Demo@1234")

    def seed_bookings(self):
        if Booking.objects.exists():
            return
        rnd = random.Random(7)
        customers, services = list(User.objects.filter(role="customer")), list(Service.objects.all())
        pools = {"pos": ["Excellent work, very professional and on time.", "Great service, highly recommend!", "Quick, clean and affordable. Very happy with the result.", "Friendly and skilled. Will book again."],
                 "neu": ["Service was okay, nothing special.", "Average experience, work was done but a bit slow."],
                 "neg": ["Arrived very late and the work was poor.", "Not satisfied, had to call again to fix the issue.", "Overpriced and unprofessional."]}
        now = timezone.now()
        for i in range(36):
            svc, cust = rnd.choice(services), rnd.choice(customers)
            created = now - timedelta(days=rnd.randint(1, 170), hours=rnd.randint(0, 20))
            status = rnd.choices(["completed", "pending", "accepted", "in_progress", "cancelled", "rejected"], [14, 5, 4, 2, 3, 2])[0]
            if status in ("pending", "accepted", "in_progress"):
                created = now - timedelta(days=rnd.randint(0, 3))
            when = now + timedelta(days=rnd.randint(1, 6)) if status in ("pending", "accepted") else created + timedelta(days=2)
            b = Booking.objects.create(customer=cust, service=svc, scheduled_for=when, price=svc.price, status=status,
                                       address=f"{rnd.randint(1, 120)}, Civil Lines, {cust.city or svc.location}")
            Booking.objects.filter(pk=b.pk).update(created_at=created)
            if status == "completed" and rnd.random() < 0.8:
                rating = rnd.choice([5, 5, 5, 4, 4, 4, 3, 2, 1])
                text = rnd.choice(pools["pos"] if rating >= 4 else pools["neu"] if rating == 3 else pools["neg"])
                label, score = lexicon_sentiment(text, rating)
                Review.objects.create(booking=b, rating=rating, comment=text, sentiment=label, sentiment_score=score)
        self.stdout.write("Created sample bookings and reviews.")
