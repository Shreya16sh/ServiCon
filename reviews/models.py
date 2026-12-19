from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Review(models.Model):
    SENTIMENTS = [("positive", "Positive"), ("neutral", "Neutral"), ("negative", "Negative")]
    BADGES = {"positive": "bg-success-subtle text-success", "neutral": "bg-secondary-subtle text-secondary",
              "negative": "bg-danger-subtle text-danger"}
    booking = models.OneToOneField("bookings.Booking", on_delete=models.CASCADE, related_name="review")
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True)
    sentiment = models.CharField(max_length=10, choices=SENTIMENTS, default="neutral")
    sentiment_score = models.FloatField(default=0)
    is_hidden = models.BooleanField(default=False, help_text="Hidden reviews are removed from the public site.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def badge_class(self):
        return self.BADGES[self.sentiment]

    def __str__(self):
        return f"{self.rating}★ – {self.booking.service.title}"
