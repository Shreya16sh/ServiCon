from django.conf import settings
from django.db import models


class Booking(models.Model):
    PENDING, ACCEPTED, REJECTED, IN_PROGRESS, COMPLETED, CANCELLED = (
        "pending", "accepted", "rejected", "in_progress", "completed", "cancelled")
    STATUSES = [(PENDING, "Pending"), (ACCEPTED, "Accepted"), (REJECTED, "Rejected"),
                (IN_PROGRESS, "In progress"), (COMPLETED, "Completed"), (CANCELLED, "Cancelled")]
    BADGES = {PENDING: "bg-warning-subtle text-warning-emphasis", ACCEPTED: "bg-info-subtle text-info-emphasis",
              REJECTED: "bg-danger-subtle text-danger", IN_PROGRESS: "bg-primary-subtle text-primary",
              COMPLETED: "bg-success-subtle text-success", CANCELLED: "bg-secondary-subtle text-secondary"}
    # action -> (required current status, new status, button label)
    PROVIDER_ACTIONS = {"accept": (PENDING, ACCEPTED, "Accept"), "reject": (PENDING, REJECTED, "Reject"),
                        "start": (ACCEPTED, IN_PROGRESS, "Start job"), "complete": (IN_PROGRESS, COMPLETED, "Mark completed")}

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings")
    service = models.ForeignKey("services.Service", on_delete=models.PROTECT, related_name="bookings")
    scheduled_for = models.DateTimeField()
    address = models.TextField()
    notes = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=12, choices=STATUSES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.pk} {self.service.title} – {self.customer}"

    @property
    def badge_class(self):
        return self.BADGES[self.status]

    @property
    def can_cancel(self):
        return self.status in (self.PENDING, self.ACCEPTED)

    @property
    def can_review(self):
        return self.status == self.COMPLETED and not hasattr(self, "review")

    @property
    def provider_actions(self):
        return [(a, label) for a, (frm, _to, label) in self.PROVIDER_ACTIONS.items() if frm == self.status]
