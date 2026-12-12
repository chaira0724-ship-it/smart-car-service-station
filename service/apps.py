import os

from django.apps import AppConfig
from django.db.models.signals import post_migrate


def ensure_permanent_admin(**kwargs):
    """Keep the owner's admin account present and usable after every migrate."""
    from django.contrib.auth.models import User

    email = os.getenv("ADMIN_EMAIL", "chaitrasahukar176@gmail.com").strip().lower()
    password = os.getenv("ADMIN_PASSWORD", "12345678")

    # Username is the email, so the account logs in by typing the Gmail address.
    user = User.objects.filter(username__iexact=email).first() or User(username=email)
    user.email = email
    user.is_active = True
    user.is_staff = True
    user.is_superuser = True
    # set_password skips the strength validators on purpose: this password was chosen by the owner.
    if not user.pk or not user.check_password(password):
        user.set_password(password)
    user.save()


class ServiceConfig(AppConfig):
    name = 'service'

    def ready(self):
        post_migrate.connect(ensure_permanent_admin, sender=self)
