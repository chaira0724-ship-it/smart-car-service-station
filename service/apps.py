import os

from django.apps import AppConfig
from django.db.models.signals import post_migrate


def ensure_default_accounts(**kwargs):
    """Keep the default admin and customer logins present and usable after every migrate."""
    from django.contrib.auth.models import User
    from .models import Customer

    admin_email = os.getenv("ADMIN_EMAIL", "chaira0724@gmail.com").strip().lower()
    customer_email = os.getenv("CUSTOMER_EMAIL", "chaitrasahukar176@gmail.com").strip().lower()

    # Username is the email, so the admin logs in by typing the Gmail address.
    admin = User.objects.filter(username__iexact=admin_email).first() or User(username=admin_email)
    admin.email = admin_email
    admin.is_active = admin.is_staff = admin.is_superuser = True
    _save_with_password(admin, os.getenv("ADMIN_PASSWORD", "12345678"))

    if customer_email == admin_email:
        return

    customer = Customer.objects.filter(email__iexact=customer_email).order_by("id").first() or Customer(
        name="Chaitra S Sahukar", phone="9000000000", email=customer_email, address="Karnataka",
    )
    user = (
        customer.user
        or User.objects.filter(username__iexact=customer_email, customer_profile=None).first()
        or User(username=customer_email)
    )
    user.email = customer_email
    user.is_active = True
    # The customer login must open the customer pages, never the admin ones.
    user.is_staff = user.is_superuser = False
    _save_with_password(user, os.getenv("CUSTOMER_PASSWORD", "12345678"))
    customer.user = user
    customer.save()


def _save_with_password(user, password):
    # set_password skips the strength validators on purpose: these passwords were chosen by the owner.
    if not user.pk or not user.check_password(password):
        user.set_password(password)
    user.save()


class ServiceConfig(AppConfig):
    name = 'service'

    def ready(self):
        post_migrate.connect(ensure_default_accounts, sender=self)
