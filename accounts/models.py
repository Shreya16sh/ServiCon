from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    CUSTOMER, PROVIDER, ADMIN = "customer", "provider", "admin"
    ROLES = [(CUSTOMER, "Customer"), (PROVIDER, "Service provider"), (ADMIN, "Administrator")]
    role = models.CharField(max_length=10, choices=ROLES, default=CUSTOMER)
    phone = models.CharField(max_length=15, blank=True)
    city = models.CharField(max_length=60, blank=True)

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.ADMIN
        super().save(*args, **kwargs)

    @property
    def is_provider(self):
        return self.role == self.PROVIDER

    @property
    def is_customer(self):
        return self.role == self.CUSTOMER

    @property
    def display_name(self):
        return self.get_full_name() or self.username
