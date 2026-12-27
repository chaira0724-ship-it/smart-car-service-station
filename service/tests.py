import re
from datetime import date, timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.staticfiles import finders
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Bill, Car, Customer, Mechanic, ServiceBooking, VehicleLocation, Feedback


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


class TemplateCompleteTests(TestCase):

    def test_no_page_is_cut_off(self):
        for template in (settings.BASE_DIR / "smartcar" / "templates").glob("*.html"):
            html = template.read_text(encoding="utf-8")
            self.assertNotIn("```", html, template.name)
            self.assertIn("</html>", html, template.name)
            if 'type="password"' in html:
                self.assertIn("js/password-eye.js", html, template.name)
            self.assertEqual(html.count("<form"), html.count("</form>"), template.name)


@PLAIN_STATIC
class PublicPageTests(TestCase):

    def test_home_links_to_every_login(self):
        response = self.client.get(reverse("home"))
        for name in ["customer_login", "mechanic_login", "admin_login"]:
            self.assertContains(response, f'href="{reverse(name)}"')

    def test_public_pages_load(self):
        for name in ["home", "customer_login", "customer_register", "mechanic_login", "admin_login"]:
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


@PLAIN_STATIC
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
            reverse("update_service_status", args=[self.booking.id]),
            {"status": "Pending"},
        )
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, "Completed")


@PLAIN_STATIC
class PermanentAdminTests(TestCase):
    # The post_migrate hook runs when the test database is created.

    def test_admin_account_exists_and_logs_in_from_login_page(self):
        user = User.objects.get(username="chaira0724@gmail.com")
        self.assertTrue(user.is_staff and user.is_superuser and user.is_active)
        response = self.client.post(reverse("customer_login"), {
            "email": "chaira0724@gmail.com", "password": "12345678",
        })
        self.assertRedirects(response, reverse("admin_dashboard"), fetch_redirect_response=False)

    def test_admin_password_is_restored_on_migrate(self):
        from service.apps import ensure_default_accounts
        user = User.objects.get(username="chaira0724@gmail.com")
        user.set_password("something-else")
        user.is_active = False
        user.save()
        ensure_default_accounts()
        user.refresh_from_db()
        self.assertTrue(user.is_active and user.check_password("12345678"))

    def test_default_customer_opens_customer_pages_only(self):
        from service.apps import ensure_default_accounts
        email = "chaitrasahukar176@gmail.com"
        User.objects.filter(username=email).update(is_staff=True, is_superuser=True)  # it used to be the admin
        ensure_default_accounts()
        ensure_default_accounts()
        self.assertEqual(Customer.objects.filter(email=email).count(), 1)
        response = self.client.post(reverse("customer_login"), {"email": email, "password": "12345678"})
        self.assertRedirects(response, reverse("customer_dashboard"))
        self.assertRedirects(self.client.get("/dashboard/"), "/admin-login/?next=/dashboard/")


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
        self.client.force_login(User.objects.get(username="chaira0724@gmail.com"))
        response = self.client.post(reverse("add_car"), {
            "customer": customer.id, "car_number": "mh12ab1234", "brand": "A", "model": "B", "year": 2021,
        })
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Car.objects.count(), 1)


@PLAIN_STATIC
class NewAccountLoginTests(TestCase):
    def register(self, username, email, phone):
        return self.client.post(reverse("customer_register"), {
            "name": "New Person", "phone": phone, "email": email, "address": "Belagavi",
            "username": username, "password": "Sturdy-Pass-482", "confirm_password": "Sturdy-Pass-482",
        })

    def test_new_account_logs_in_with_its_email_and_password(self):
        self.register("NewUser", "new@example.com", "9000000001")
        self.assertTrue(User.objects.filter(username="NewUser").exists())
        response = self.client.post(reverse("customer_login"), {"email": "New@Example.com", "password": "Sturdy-Pass-482"})
        self.assertRedirects(response, reverse("customer_dashboard"))

    def test_taken_username_is_rejected_not_renamed(self):
        self.register("NewUser", "new@example.com", "9000000001")
        response = self.register("newuser", "other@example.com", "9000000002")
        self.assertContains(response, "already taken")
        self.assertEqual(User.objects.filter(username__iexact="newuser").count(), 1)

    def test_wrong_password_fails(self):
        self.register("NewUser", "new@example.com", "9000000001")
        response = self.client.post(reverse("customer_login"), {"email": "new@example.com", "password": "wrong-pass-123"})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)


@PLAIN_STATIC
class BookingDateAndQrTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user("cust", password="Strong-pass-123")
        self.staff = User.objects.create_user("boss", password="Strong-pass-123", is_staff=True)
        customer = Customer.objects.create(
            user=self.user, name="Ravi", phone="9000000002", email="ravi@example.com", address="Pune",
        )
        self.car = Car.objects.create(
            customer=customer, car_number="MH12AB1234", brand="Maruti", model="Swift", year=2020,
        )

    def test_past_dates_blocked_for_customer_and_admin(self):
        today = timezone.localdate()
        for user, url in [(self.user, "book_service"), (self.staff, "add_booking")]:
            self.client.force_login(user)
            self.assertContains(self.client.get(reverse(url)), f'min="{today.isoformat()}"')
            for day, added in [(today - timedelta(days=1), 0), (today, 1), (today + timedelta(days=1), 1)]:
                before = ServiceBooking.objects.count()
                self.client.post(reverse(url), {
                    "car": self.car.id, "service_type": "Oil Change", "booking_date": day.isoformat(),
                })
                self.assertEqual(ServiceBooking.objects.count() - before, added, (url, day))

    def test_payment_qr_is_customer_only(self):
        booking = ServiceBooking.objects.create(
            car=self.car, service_type="Oil Change", booking_date=timezone.localdate(), status="Completed",
        )
        bill = Bill.objects.create(booking=booking, service_charge=100, parts_charge=50, total_amount=150)
        url = reverse("payment_qr", args=[bill.id])
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertNotContains(self.client.get(reverse("bills")), url)

    def test_old_booking_can_be_edited_but_not_moved_to_another_past_date(self):
        old = timezone.localdate() - timedelta(days=5)
        booking = ServiceBooking.objects.create(car=self.car, service_type="Oil Change", booking_date=old)
        self.client.force_login(self.staff)
        for day, status, code in [(old, "In Progress", 302), (old + timedelta(days=1), "Completed", 400)]:
            response = self.client.post(reverse("edit_booking", args=[booking.id]), {
                "car": self.car.id, "service_type": "Oil Change",
                "booking_date": day.isoformat(), "status": status,
            })
            self.assertEqual(response.status_code, code)
        booking.refresh_from_db()
        self.assertEqual((booking.booking_date, booking.status), (old, "In Progress"))

    def test_ongoing_service_can_be_billed_paid_and_finished(self):
        mechanic_user = User.objects.create_user("mech", password="Strong-pass-123")
        mechanic = Mechanic.objects.create(user=mechanic_user, name="Sam", phone="9", specialization="Engine")
        booking = ServiceBooking.objects.create(
            car=self.car, service_type="Oil Change", booking_date=timezone.localdate(), mechanic=mechanic,
        )
        data = {"booking": booking.id, "service_charge": "100", "parts_charge": "50", "payment_status": "Unpaid"}
        self.client.force_login(self.staff)
        self.client.post(reverse("add_bill"), data)
        self.assertFalse(Bill.objects.exists())  # still Pending: not billable
        ServiceBooking.objects.update(status="In Progress")
        self.client.post(reverse("add_bill"), data)
        bill = Bill.objects.get()
        # A bill already raised can be marked Paid whatever the booking status is.
        ServiceBooking.objects.update(status="Pending")
        self.client.post(reverse("edit_bill", args=[bill.id]), {**data, "payment_status": "Paid"})
        bill.refresh_from_db()
        self.assertEqual(bill.payment_status, "Paid")
        self.client.force_login(mechanic_user)
        self.client.post(reverse("update_service_status", args=[booking.id]), {"status": "Completed"})
        booking.refresh_from_db()
        self.assertEqual(booking.status, "Completed")

    def test_customer_edits_own_profile(self):
        Customer.objects.create(name="Other", phone="9000000009", email="other@example.com", address="Pune")
        self.client.force_login(self.user)
        url = reverse("customer_edit_profile")
        good = {"name": "Ravi K", "phone": "9111111111", "email": "New@example.com", "address": "Mandya"}
        for bad in [{"phone": "9000000009"}, {"email": "OTHER@example.com"}, {"email": "nope"}, {"name": ""}, {"phone": "9" * 16}]:
            self.assertEqual(self.client.post(url, {**good, **bad}).status_code, 200, bad)
        self.assertEqual(Customer.objects.get(user=self.user).name, "Ravi")
        self.assertRedirects(self.client.post(url, good), reverse("customer_dashboard"))
        self.user.refresh_from_db()
        self.assertEqual((self.user.customer_profile.address, self.user.email), ("Mandya", "new@example.com"))

    def test_admin_login_page(self):
        response = self.client.get(reverse("bills"))
        self.assertRedirects(response, "/admin-login/?next=/bills/")
        for name, password in [("cust", "Strong-pass-123"), ("boss", "wrong")]:
            response = self.client.post("/admin-login/", {"username": name, "password": password})
            self.assertContains(response, "Invalid Administrator Login Details")
        good = {"username": "boss", "password": "Strong-pass-123"}
        self.assertRedirects(self.client.post("/admin-login/?next=/bills/", good), "/bills/")
        self.assertRedirects(self.client.get("/admin-login/?next=//evil.example/"), reverse("admin_dashboard"))

    def test_username_that_looks_like_an_email_cannot_take_over_that_login(self):
        User.objects.create_user("ravi@example.com", password="Other-pass-123")
        url = reverse("customer_login")
        self.client.post(url, {"email": "ravi@example.com", "password": "Other-pass-123"})
        self.assertNotIn("_auth_user_id", self.client.session)
        self.client.post(url, {"email": "ravi@example.com", "password": "Strong-pass-123"})
        self.assertEqual(self.client.session["_auth_user_id"], str(self.user.id))

    def test_admin_adds_a_mechanic_from_the_page(self):
        self.client.force_login(self.staff)
        url = reverse("add_mechanic")
        page = self.client.get(url)
        for text in ['name="name"', 'name="phone"', 'name="specialization"', 'type="submit"']:
            self.assertContains(page, text)
        good = {"name": "Sam", "phone": "9000000003", "specialization": "Engine"}
        for bad in [{"name": " "}, {"phone": "9" * 16}, {"specialization": ""}]:
            self.assertEqual(self.client.post(url, {**good, **bad}).status_code, 200, bad)
        self.assertFalse(Mechanic.objects.exists())
        self.assertRedirects(self.client.post(url, good), reverse("mechanics"))
        self.assertEqual(Mechanic.objects.get().phone, "9000000003")

    def test_admin_lists_have_no_add_buttons(self):
        self.client.force_login(self.staff)
        for page, add in [("customers", "add_customer"), ("cars", "add_car"), ("bookings", "add_booking")]:
            self.assertNotContains(self.client.get(reverse(page)), reverse(add))

    def test_gps_position_goes_from_assigned_mechanic_to_car_owner_only(self):
        mech_user = User.objects.create_user("mech", password="Strong-pass-123")
        other_mech = User.objects.create_user("mech2", password="Strong-pass-123")
        other_customer = User.objects.create_user("cust2", password="Strong-pass-123")
        mechanic = Mechanic.objects.create(user=mech_user, name="Sam", phone="1", specialization="Engine")
        Mechanic.objects.create(user=other_mech, name="Tom", phone="2", specialization="Engine")
        booking = ServiceBooking.objects.create(
            car=self.car, service_type="Oil Change", booking_date=date.today(), mechanic=mechanic,
        )
        share, view = reverse("share_location", args=[booking.id]), reverse("vehicle_locations")
        here = {"latitude": "12.97", "longitude": "77.59"}

        def seen_by(user):
            self.client.force_login(user)
            return self.client.get(view).json()["locations"]

        for user in [other_mech, self.user, self.staff]:
            self.client.force_login(user)
            self.assertEqual(self.client.post(share, here).status_code, 404)

        self.client.force_login(mech_user)
        for bad in [{}, {"latitude": "nan", "longitude": "1"}, {"latitude": "91", "longitude": "1"}]:
            self.assertEqual(self.client.post(share, bad).status_code, 400)
        self.assertEqual(self.client.get(share).status_code, 405)
        self.assertEqual(self.client.post(share, here).status_code, 200)

        self.assertEqual([(x["latitude"], x["longitude"]) for x in seen_by(self.user)], [(12.97, 77.59)])
        self.assertEqual(seen_by(other_customer), [])

        VehicleLocation.objects.update(updated_at=timezone.now() - timedelta(minutes=3))
        self.assertEqual(seen_by(self.user), [])

        self.client.force_login(mech_user)
        self.client.post(share, here)
        self.client.post(share, {"stop": "1"})
        self.assertEqual(seen_by(self.user), [])

    def test_only_the_owner_can_rate_and_only_after_completion(self):
        booking = ServiceBooking.objects.create(
            car=self.car, service_type="Oil Change", booking_date=date.today(),
        )
        url = reverse("rate_service", args=[booking.id])
        good = {"rating": "4", "comment": "Quick <b>work</b>"}

        self.client.force_login(self.user)
        self.client.post(url, good)
        self.assertFalse(Feedback.objects.exists())

        ServiceBooking.objects.update(status="Completed")
        self.client.force_login(User.objects.create_user("cust2", password="Strong-pass-123"))
        self.assertEqual(self.client.post(url, good).status_code, 404)

        self.client.force_login(self.user)
        self.assertContains(self.client.get(reverse("customer_dashboard")), "Rate Service")
        for bad in [{}, {"rating": "0"}, {"rating": "6"}, {"rating": "x"}, {"rating": "5", "comment": "a" * 501}]:
            self.assertEqual(self.client.post(url, bad).status_code, 200)
        self.assertFalse(Feedback.objects.exists())

        self.client.post(url, good)
        self.client.post(url, {**good, "rating": "2"})
        self.assertEqual(Feedback.objects.get().rating, 2)
        self.assertContains(self.client.get(reverse("customer_dashboard")), "★★☆☆☆")

        self.client.force_login(self.staff)
        page = self.client.get(reverse("admin_dashboard"))
        self.assertContains(page, "2.0 out of 5")
        self.assertContains(page, "Quick &lt;b&gt;work&lt;/b&gt;")
