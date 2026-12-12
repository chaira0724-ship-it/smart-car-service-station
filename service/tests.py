import re
from datetime import date
from decimal import Decimal

from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.staticfiles import finders
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Bill, Car, Customer, Mechanic, ServiceBooking


# Plain storage so page tests don't need collectstatic.
PLAIN_STATIC = override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})


class StaticFilesTests(TestCase):

    def test_every_static_tag_points_to_a_real_file(self):
        # A missing file 500s the page in production (manifest storage).
        pattern = re.compile(r"""{%\s*static\s+['"]([^'"]+)['"]""")
        for template in (settings.BASE_DIR / "smartcar" / "templates").rglob("*.html"):
            for path in pattern.findall(template.read_text(encoding="utf-8")):
                self.assertIsNotNone(finders.find(path), f"{template.name}: {path}")


@PLAIN_STATIC
class PublicPageTests(TestCase):

    def test_public_pages_load(self):
        for name in ["home", "customer_login", "customer_register", "mechanic_login"]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)


@PLAIN_STATIC
class RegisterTests(TestCase):

    def test_common_password_is_rejected(self):
        self.client.post(reverse("customer_register"), {
            "name": "Asha", "phone": "9000000001", "email": "asha@example.com",
            "address": "Pune", "username": "asha",
            "password": "password123", "confirm_password": "password123",
        })
        self.assertFalse(User.objects.filter(username="asha").exists())


class BillingAndStatusTests(TestCase):

    def setUp(self):
        customer = Customer.objects.create(
            name="Ravi", phone="9000000002", email="ravi@example.com", address="Pune",
        )
        car = Car.objects.create(
            customer=customer, car_number="MH12AB1234", brand="Maruti", model="Swift", year=2020,
        )
        mechanic_user = User.objects.create_user("mech", password="Strong-pass-123")
        self.mechanic = Mechanic.objects.create(
            user=mechanic_user, name="Sam", phone="9000000003", specialization="Engine",
        )
        self.booking = ServiceBooking.objects.create(
            car=car, service_type="Oil Change", booking_date=date.today(),
            status="Completed", mechanic=self.mechanic,
        )
        self.bill = Bill.objects.create(
            booking=self.booking, service_charge=100, parts_charge=50, total_amount=150,
        )
        self.admin = User.objects.create_user("admin", password="Strong-pass-123", is_staff=True)

    def edit_bill(self, **fields):
        data = {"booking": self.booking.id, "service_charge": "200", "parts_charge": "30",
                "total_amount": "1", "payment_status": "Paid", **fields}
        self.client.force_login(self.admin)
        self.client.post(reverse("edit_bill", args=[self.bill.id]), data)
        self.bill.refresh_from_db()

    def test_edit_bill_calculates_total_on_server(self):
        self.edit_bill()
        self.assertEqual(self.bill.total_amount, Decimal("230"))
        self.assertEqual(self.bill.payment_status, "Paid")

    def test_edit_bill_rejects_bad_charges(self):
        for bad in ["-5", "abc", "NaN"]:
            self.edit_bill(service_charge=bad)
            self.assertEqual(self.bill.total_amount, Decimal("150"), bad)

    def test_mechanic_cannot_reopen_billed_booking(self):
        self.client.force_login(self.mechanic.user)
        self.client.post(
            reverse("mechanic_update_booking_status", args=[self.booking.id]),
            {"status": "Pending"},
        )
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, "Completed")


@PLAIN_STATIC
class PermanentAdminTests(TestCase):
    # The post_migrate hook runs when the test database is created.

    def test_admin_account_exists_and_logs_in_from_login_page(self):
        user = User.objects.get(username="chaitrasahukar176@gmail.com")
        self.assertTrue(user.is_staff and user.is_superuser and user.is_active)
        response = self.client.post(reverse("customer_login"), {
            "username": "chaitrasahukar176@gmail.com", "password": "12345678",
        })
        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)

    def test_admin_password_is_restored_on_migrate(self):
        from service.apps import ensure_permanent_admin
        user = User.objects.get(username="chaitrasahukar176@gmail.com")
        user.set_password("something-else")
        user.is_active = False
        user.save()
        ensure_permanent_admin()
        user.refresh_from_db()
        self.assertTrue(user.is_active and user.check_password("12345678"))


@PLAIN_STATIC
class ReportValidationTests(TestCase):

    def test_register_rejects_invalid_email(self):
        self.client.post(reverse("customer_register"), {
            "name": "Asha", "phone": "9000000001", "email": "not-an-email",
            "address": "Pune", "username": "asha",
            "password": "Strong-pass-123", "confirm_password": "Strong-pass-123",
        })
        self.assertFalse(User.objects.filter(username="asha").exists())

    def test_admin_duplicate_car_number_is_rejected(self):
        customer = Customer.objects.create(
            name="Ravi", phone="9000000002", email="ravi@example.com", address="Pune",
        )
        Car.objects.create(customer=customer, car_number="MH12AB1234", brand="A", model="B", year=2020)
        self.client.force_login(User.objects.get(username="chaitrasahukar176@gmail.com"))
        response = self.client.post(reverse("add_car"), {
            "customer": customer.id, "car_number": "mh12ab1234", "brand": "A", "model": "B", "year": 2021,
        })
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Car.objects.count(), 1)


class NewAccountLoginTests(TestCase):
    def register(self, username, email, phone):
        return self.client.post(reverse("customer_register"), {
            "name": "New Person", "phone": phone, "email": email, "address": "Belagavi",
            "username": username, "password": "Sturdy-Pass-482", "confirm_password": "Sturdy-Pass-482",
        })

    def test_new_account_logs_in_with_its_username_and_password(self):
        self.register("NewUser", "new@example.com", "9000000001")
        self.assertTrue(User.objects.filter(username="NewUser").exists())
        response = self.client.post(reverse("customer_login"), {"username": "newuser", "password": "Sturdy-Pass-482"})
        self.assertRedirects(response, reverse("customer_dashboard"))

    def test_taken_username_is_rejected_not_renamed(self):
        self.register("NewUser", "new@example.com", "9000000001")
        response = self.register("newuser", "other@example.com", "9000000002")
        self.assertContains(response, "already taken")
        self.assertEqual(User.objects.filter(username__iexact="newuser").count(), 1)

    def test_wrong_password_fails(self):
        self.register("NewUser", "new@example.com", "9000000001")
        response = self.client.post(reverse("customer_login"), {"username": "NewUser", "password": "wrong-pass-123"})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)
