

from decimal import Decimal, InvalidOperation

from io import BytesIO

import base64

import os

from urllib.parse import urlencode

import qrcode

from django.contrib import messages

from django.contrib.auth import authenticate, login, logout

from django.contrib.auth.decorators import login_required, user_passes_test

from django.contrib.auth.models import User

from django.contrib.auth.password_validation import validate_password

from django.core.exceptions import ValidationError

from django.core.validators import validate_email

from django.db import IntegrityError, transaction

from django.db.models import Avg, Q, Sum

from django.http import HttpResponseForbidden, JsonResponse

from django.utils.http import url_has_allowed_host_and_scheme

from django.shortcuts import render, redirect, get_object_or_404

from django.views.decorators.http import require_POST

import json

from datetime import date, timedelta

from django.db.models import Count

from django.db.models.functions import TruncMonth

from django.utils import timezone

from .models import (

    Customer,

    Car,

    ServiceBooking,

    Mechanic,

    Bill,

    Notification,

    VehicleLocation,

    Feedback,

)

# =========================================================

# ADMIN PERMISSION CHECK

# =========================================================

def is_admin(user):

    return user.is_authenticated and user.is_staff

admin_required = user_passes_test(

    is_admin,

    login_url="/admin-login/"

)

# Bills can be raised for ongoing or completed services.
BILLABLE_STATUSES = ["In Progress", "Completed"]

# =========================================================

# HOME

# =========================================================

def home(request):

    return render(request, "home.html")

# =========================================================

# CUSTOMER MANAGEMENT

# =========================================================

@admin_required

def customers(request):

    search = request.GET.get("search", "").strip()

    customer_list = Customer.objects.all()

    if search:

        customer_list = customer_list.filter(

            Q(name__icontains=search)

            | Q(phone__icontains=search)

            | Q(email__icontains=search)

        )

    return render(

        request,

        "customers.html",

        {

            "customers": customer_list,

            "search": search,

        },

    )

@admin_required

def add_customer(request):

    if request.method == "POST":

        Customer.objects.create(

            name=request.POST.get("name"),

            phone=request.POST.get("phone"),

            email=request.POST.get("email"),

            address=request.POST.get("address"),

        )

        return redirect("customers")

    return render(request, "add_customer.html")

@admin_required

def edit_customer(request, customer_id):

    customer = get_object_or_404(Customer, id=customer_id)

    if request.method == "POST":

        customer.name = request.POST.get("name")

        customer.phone = request.POST.get("phone")

        customer.email = request.POST.get("email")

        customer.address = request.POST.get("address")

        customer.save()

        return redirect("customers")

    return render(

        request,

        "edit_customer.html",

        {"customer": customer},

    )

# =========================================================

# VEHICLE MANAGEMENT

# =========================================================

@admin_required

def cars(request):

    search = request.GET.get("search", "").strip()

    car_list = Car.objects.all()

    if search:

        car_list = car_list.filter(

            Q(car_number__icontains=search)

            | Q(brand__icontains=search)

            | Q(model__icontains=search)

            | Q(customer__name__icontains=search)

        )

    return render(

        request,

        "cars.html",

        {

            "cars": car_list,

            "search": search,

        },

    )

@admin_required

def add_car(request):

    if request.method == "POST":

        customer = get_object_or_404(

            Customer,

            id=request.POST.get("customer"),

        )

        car_number = request.POST.get("car_number", "").strip()

        if Car.objects.filter(car_number__iexact=car_number).exists():

            return render(

                request,

                "add_car.html",

                {"customers": Customer.objects.all()},

                status=400,

            )

        Car.objects.create(

            customer=customer,

            car_number=car_number,

            brand=request.POST.get("brand"),

            model=request.POST.get("model"),

            year=request.POST.get("year"),

        )

        return redirect("cars")

    return render(

        request,

        "add_car.html",

        {"customers": Customer.objects.all()},

    )

@admin_required

def edit_car(request, car_id):

    car = get_object_or_404(Car, id=car_id)

    if request.method == "POST":

        customer = get_object_or_404(

            Customer,

            id=request.POST.get("customer"),

        )

        car_number = request.POST.get("car_number", "").strip()

        if Car.objects.filter(car_number__iexact=car_number).exclude(id=car.id).exists():

            return render(

                request,

                "edit_car.html",

                {"car": car, "customers": Customer.objects.all()},

                status=400,

            )

        car.customer = customer

        car.car_number = car_number

        car.brand = request.POST.get("brand")

        car.model = request.POST.get("model")

        car.year = request.POST.get("year")

        car.save()

        return redirect("cars")

    return render(

        request,

        "edit_car.html",

        {

            "car": car,

            "customers": Customer.objects.all(),

        },

    )

# =========================================================

# SERVICE BOOKING MANAGEMENT

# =========================================================

@admin_required

def bookings(request):

    search = request.GET.get("search", "").strip()

    status = request.GET.get("status", "").strip()

    booking_list = ServiceBooking.objects.all()

    if search:

        booking_list = booking_list.filter(

            Q(car__car_number__icontains=search)

            | Q(car__customer__name__icontains=search)

            | Q(service_type__icontains=search)

            | Q(description__icontains=search)

        )

    if status:

        booking_list = booking_list.filter(status__iexact=status)

    return render(

        request,

        "bookings.html",

        {

            "bookings": booking_list,

            "search": search,

            "status": status,

        },

    )

@admin_required

def add_booking(request):

    if request.method == "POST":

        car = get_object_or_404(

            Car,

            id=request.POST.get("car"),

        )

        try:
            booking_date = date.fromisoformat(request.POST.get("booking_date", ""))
        except ValueError:
            booking_date = None

        if booking_date is None or booking_date < timezone.localdate():
            return render(
                request,
                "add_booking.html",
                {
                    "cars": Car.objects.all(),
                    "error": "Please select today or a future date.",
                },
                status=400,
            )

        booking = ServiceBooking.objects.create(

            car=car,

            service_type=request.POST.get("service_type"),

            booking_date=booking_date,

            status=request.POST.get("status") or "Pending",

            description=request.POST.get("description", ""),

        )

        Notification.objects.create(

            customer=booking.car.customer,

            message=(

                f"A {booking.service_type} booking has been created "

                f"for your vehicle {booking.car.car_number}. "

                f"Current status: {booking.status}."

            ),

        )

        messages.success(request, "Booking created successfully!")

        return redirect("bookings")

    return render(

        request,

        "add_booking.html",

        {"cars": Car.objects.all()},

    )

@admin_required

def edit_booking(request, booking_id):

    booking = get_object_or_404(ServiceBooking, id=booking_id)

    context = {
        "booking": booking,
        "cars": Car.objects.all(),
        "mechanics": Mechanic.objects.all(),
        "min_date": min(booking.booking_date, timezone.localdate()),
    }

    if request.method == "POST":

        try:
            new_date = date.fromisoformat(request.POST.get("booking_date", ""))
        except ValueError:
            new_date = None

        # An old booking may keep its date, but no booking may be moved into the past.
        if new_date is None or (
            new_date != booking.booking_date and new_date < timezone.localdate()
        ):
            context["error"] = "Please select today or a future date."
            return render(request, "edit_booking.html", context, status=400)

        old_status = booking.status

        car = get_object_or_404(

            Car,

            id=request.POST.get("car"),

        )

        mechanic_id = request.POST.get("mechanic")

        booking.car = car

        booking.service_type = request.POST.get("service_type")

        booking.booking_date = new_date

        booking.status = request.POST.get("status") or "Pending"

        booking.description = request.POST.get("description", "")

        if mechanic_id:

            booking.mechanic = get_object_or_404(

                Mechanic,

                id=mechanic_id,

            )

        else:

            booking.mechanic = None

        booking.save()

        if old_status != booking.status:

            Notification.objects.create(

                customer=booking.car.customer,

                message=(

                    f"Your {booking.service_type} booking for "

                    f"{booking.car.car_number} changed from "

                    f"{old_status} to {booking.status}."

                ),

            )

        messages.success(request, "Booking updated successfully!")

        return redirect("bookings")

    return render(request, "edit_booking.html", context)


# =========================================================

# MECHANIC MANAGEMENT

# =========================================================

@admin_required

def mechanics(request):

    search = request.GET.get("search", "").strip()

    mechanic_list = Mechanic.objects.all()

    if search:

        mechanic_list = mechanic_list.filter(

            Q(name__icontains=search)

            | Q(phone__icontains=search)

            | Q(specialization__icontains=search)

        )

    return render(

        request,

        "mechanics.html",

        {

            "mechanics": mechanic_list,

            "search": search,

        },

    )

def _mechanic_form(request, mechanic, template):
    if request.method == "POST":
        for field in ["name", "phone", "specialization"]:
            setattr(mechanic, field, request.POST.get(field, "").strip())
        try:
            mechanic.full_clean()
        except ValidationError as error:
            for field, errors in error.message_dict.items():
                messages.error(request, f"{field.title()}: {' '.join(errors)}")
        else:
            mechanic.save()
            return redirect("mechanics")

    return render(request, template, {"mechanic": mechanic})


@admin_required
def add_mechanic(request):
    return _mechanic_form(request, Mechanic(), "add_mechanic.html")


@admin_required
def edit_mechanic(request, mechanic_id):
    return _mechanic_form(
        request, get_object_or_404(Mechanic, id=mechanic_id), "edit_mechanic.html",
    )


# =========================================================

# BILLING MANAGEMENT

# =========================================================

@admin_required

def bills(request):

    search = request.GET.get("search", "").strip()

    payment_status = request.GET.get("payment_status", "").strip()

    bill_list = Bill.objects.all()

    if search:

        bill_list = bill_list.filter(

            Q(booking__car__car_number__icontains=search)

            | Q(booking__car__customer__name__icontains=search)

            | Q(booking__service_type__icontains=search)

            | Q(payment_status__icontains=search)

        )

    if payment_status:

        bill_list = bill_list.filter(

            payment_status__iexact=payment_status

        )

    return render(

        request,

        "bills.html",

        {

            "bills": bill_list,

            "search": search,

            "payment_status": payment_status,

        },

    )

@admin_required

def add_bill(request):

    if request.method == "POST":

        booking = get_object_or_404(

            ServiceBooking,

            id=request.POST.get("booking"),

        )

        if booking.status not in BILLABLE_STATUSES:

            messages.error(

                request,

                "A bill can only be created for an ongoing or completed service.",

            )

            return redirect("bills")

        # Do not allow a second bill for the same booking.

        if Bill.objects.filter(booking=booking).exists():

            messages.error(

                request,

                "A bill already exists for this booking.",

            )

            return redirect("bills")

        try:

            service_charge = Decimal(

                request.POST.get("service_charge", "0")

            )

            parts_charge = Decimal(

                request.POST.get("parts_charge", "0")

            )

            if service_charge < 0 or parts_charge < 0:

                messages.error(request, "Charges cannot be negative.")

                return redirect("bills")

            # Calculate the total on the server.

            total_amount = service_charge + parts_charge

            payment_status = request.POST.get(

                "payment_status",

                "Unpaid",

            )

            if payment_status not in ["Paid", "Unpaid"]:

                payment_status = "Unpaid"

            bill = Bill.objects.create(

                booking=booking,

                service_charge=service_charge,

                parts_charge=parts_charge,

                total_amount=total_amount,

                payment_status=payment_status,

            )

            Notification.objects.create(

                customer=booking.car.customer,

                message=(

                    f"A bill of ₹{bill.total_amount} has been created "

                    f"for your {booking.service_type} service "

                    f"(vehicle {booking.car.car_number})."

                ),

            )

            messages.success(request, "Bill created successfully!")

            return redirect("bills")

        except (InvalidOperation, TypeError, ValueError):

            messages.error(

                request,

                "Please enter valid numbers for the charges.",

            )

            return redirect("bills")

    # Show billable bookings without an existing bill.

    billable_bookings = ServiceBooking.objects.filter(

        status__in=BILLABLE_STATUSES

    ).exclude(

        bill__isnull=False

    )

    return render(

        request,

        "add_bill.html",

        {"bookings": billable_bookings},

    )

@admin_required

def edit_bill(request, bill_id):

    bill = get_object_or_404(Bill, id=bill_id)

    if request.method == "POST":

        booking = get_object_or_404(

            ServiceBooking,

            id=request.POST.get("booking"),

        )

        if booking.id != bill.booking_id and booking.status not in BILLABLE_STATUSES:

            messages.error(

                request,

                "A bill can only be created for an ongoing or completed service.",

            )

            return redirect("bills")

        if Bill.objects.filter(booking=booking).exclude(id=bill.id).exists():

            messages.error(

                request,

                "A bill already exists for this booking.",

            )

            return redirect("bills")

        try:

            service_charge = Decimal(

                request.POST.get("service_charge", "0")

            )

            parts_charge = Decimal(

                request.POST.get("parts_charge", "0")

            )

            # is_finite first: comparing NaN raises InvalidOperation.

            if not (

                service_charge.is_finite()

                and parts_charge.is_finite()

                and service_charge >= 0

                and parts_charge >= 0

            ):

                raise ValueError

        except (InvalidOperation, TypeError, ValueError):

            messages.error(

                request,

                "Please enter valid, non-negative charges.",

            )

            return redirect("bills")

        payment_status = request.POST.get("payment_status")

        if payment_status not in ["Paid", "Unpaid"]:

            payment_status = "Unpaid"

        bill.booking = booking

        bill.service_charge = service_charge

        bill.parts_charge = parts_charge

        # Calculate the total on the server.

        bill.total_amount = service_charge + parts_charge

        bill.payment_status = payment_status

        bill.save()

        messages.success(request, "Bill updated successfully!")

        return redirect("bills")

    return render(

        request,

        "edit_bill.html",

        {

            "bill": bill,

            "bookings": ServiceBooking.objects.all(),

        },

    )

# =========================================================

# ADMIN DASHBOARD

# =========================================================

@admin_required
def admin_dashboard(request):
    # --------------------------------------------------
    # SUMMARY CARDS (ALL-TIME TOTALS)
    # --------------------------------------------------
    customer_count = Customer.objects.count()
    car_count = Car.objects.count()
    booking_count = ServiceBooking.objects.count()
    mechanic_count = Mechanic.objects.count()
    bill_count = Bill.objects.count()

    pending_bookings = ServiceBooking.objects.filter(status__iexact="Pending").count()
    in_progress_bookings = ServiceBooking.objects.filter(status__iexact="In Progress").count()
    completed_bookings = ServiceBooking.objects.filter(status__iexact="Completed").count()
    paid_bills = Bill.objects.filter(payment_status__iexact="Paid").count()
    unpaid_bills = Bill.objects.filter(payment_status__iexact="Unpaid").count()

    total_revenue = (
        Bill.objects.filter(payment_status__iexact="Paid")
        .aggregate(total=Sum("total_amount"))["total"] or 0
    )

    # --------------------------------------------------
    # DATE FILTERS: preserve the submitted values
    # --------------------------------------------------
    today = timezone.localdate()
    default_start = today - timedelta(days=180)
    start_date_text = request.GET.get("start_date", "").strip()
    end_date_text = request.GET.get("end_date", "").strip()

    # Defaults are applied only on a fresh page load.
    if not start_date_text and not end_date_text:
        start_date_text = default_start.isoformat()
        end_date_text = today.isoformat()

    try:
        start_date = date.fromisoformat(start_date_text)
        end_date = date.fromisoformat(end_date_text)
        if start_date > end_date:
            raise ValueError("Start date must not be after end date")
        if end_date > today:
            raise ValueError("End date cannot be in the future")
    except (ValueError, TypeError):
        start_date = default_start
        end_date = today
        start_date_text = start_date.isoformat()
        end_date_text = end_date.isoformat()
    else:
        # Keep canonical YYYY-MM-DD strings for <input type=date>.
        start_date_text = start_date.isoformat()
        end_date_text = end_date.isoformat()

    # --------------------------------------------------
    # FILTER BOOKINGS AND BILLS BY SELECTED DATES
    # --------------------------------------------------
    filtered_bookings = ServiceBooking.objects.filter(
        booking_date__gte=start_date,
        booking_date__lte=end_date,
    )
    filtered_bills = Bill.objects.filter(
        booking__booking_date__gte=start_date,
        booking__booking_date__lte=end_date,
    )

    filtered_booking_count = filtered_bookings.count()
    filtered_pending_count = filtered_bookings.filter(status__iexact="Pending").count()
    filtered_in_progress_count = filtered_bookings.filter(status__iexact="In Progress").count()
    filtered_completed_count = filtered_bookings.filter(status__iexact="Completed").count()
    filtered_paid_count = filtered_bills.filter(payment_status__iexact="Paid").count()
    filtered_unpaid_count = filtered_bills.filter(payment_status__iexact="Unpaid").count()

    filtered_total_billed = (
        filtered_bills.aggregate(total=Sum("total_amount"))["total"] or 0
    )
    collected_revenue = (
        filtered_bills.filter(payment_status__iexact="Paid")
        .aggregate(total=Sum("total_amount"))["total"] or 0
    )
    outstanding_amount = (
        filtered_bills.filter(payment_status__iexact="Unpaid")
        .aggregate(total=Sum("total_amount"))["total"] or 0
    )
    completion_rate = round(filtered_completed_count / filtered_booking_count * 100, 1) if filtered_booking_count else 0

    # --------------------------------------------------
    # MONTHLY BOOKINGS CHART
    # --------------------------------------------------
    monthly_bookings = (
        filtered_bookings.annotate(month=TruncMonth("booking_date"))
        .values("month").annotate(total=Count("id")).order_by("month")
    )
    monthly_booking_labels = [item["month"].strftime("%b %Y") for item in monthly_bookings]
    monthly_booking_values = [item["total"] for item in monthly_bookings]

    # --------------------------------------------------
    # MONTHLY PAID REVENUE CHART
    # Revenue is grouped by booking date because the Bill model has no payment date.
    # --------------------------------------------------
    monthly_revenue = (
        filtered_bills.filter(payment_status__iexact="Paid")
        .annotate(month=TruncMonth("booking__booking_date"))
        .values("month").annotate(total=Sum("total_amount")).order_by("month")
    )
    monthly_revenue_labels = [item["month"].strftime("%b %Y") for item in monthly_revenue]
    monthly_revenue_values = [float(item["total"] or 0) for item in monthly_revenue]

    # --------------------------------------------------
    # MOST-BOOKED SERVICE TYPES
    # --------------------------------------------------
    service_summary = (
        filtered_bookings.values("service_type")
        .annotate(total=Count("id")).order_by("-total", "service_type")[:8]
    )
    service_labels = [item["service_type"] or "Other" for item in service_summary]
    service_values = [item["total"] for item in service_summary]

    # --------------------------------------------------
    # MECHANIC WORKLOAD
    # --------------------------------------------------
    mechanic_summary = (
        filtered_bookings.filter(mechanic__isnull=False)
        .values("mechanic__name")
        .annotate(total=Count("id")).order_by("-total", "mechanic__name")[:8]
    )
    mechanic_labels = [item["mechanic__name"] or "Unnamed mechanic" for item in mechanic_summary]
    mechanic_values = [item["total"] for item in mechanic_summary]

    # --------------------------------------------------
    # TEMPLATE CONTEXT
    # --------------------------------------------------
    context = {
        # Existing all-time dashboard cards
        "customer_count": customer_count,
        "car_count": car_count,
        "booking_count": booking_count,
        "mechanic_count": mechanic_count,
        "bill_count": bill_count,
        "pending_bookings": pending_bookings,
        "in_progress_bookings": in_progress_bookings,
        "completed_bookings": completed_bookings,
        "paid_bills": paid_bills,
        "unpaid_bills": unpaid_bills,
        "total_revenue": total_revenue,
        # Date inputs: these values are sent back after Apply Filters
        "start_date": start_date_text,
        "end_date": end_date_text,
        # Date-filtered analytics
        "filtered_booking_count": filtered_booking_count,
        "filtered_pending_count": filtered_pending_count,
        "filtered_in_progress_count": filtered_in_progress_count,
        "filtered_completed_count": filtered_completed_count,
        "filtered_paid_count": filtered_paid_count,
        "filtered_unpaid_count": filtered_unpaid_count,
        "filtered_total_billed": filtered_total_billed,
        "collected_revenue": collected_revenue,
        "outstanding_amount": outstanding_amount,
        "completion_rate": completion_rate,
        # Chart JSON
        "monthly_booking_labels_json": json.dumps(monthly_booking_labels),
        "monthly_booking_values_json": json.dumps(monthly_booking_values),
        "monthly_revenue_labels_json": json.dumps(monthly_revenue_labels),
        "monthly_revenue_values_json": json.dumps(monthly_revenue_values),
        "service_labels_json": json.dumps(service_labels),
        "service_values_json": json.dumps(service_values),
        "mechanic_labels_json": json.dumps(mechanic_labels),
        "mechanic_values_json": json.dumps(mechanic_values),

        # Customer ratings
        "feedback_count": Feedback.objects.count(),
        "average_rating": Feedback.objects.aggregate(average=Avg("rating"))["average"],
        "recent_feedback": Feedback.objects.select_related(
            "booking__car__customer", "booking__mechanic"
        ).order_by("-updated_at")[:5],
    }
    return render(request, "dashboard.html", context)


@login_required
def payment_qr(request, bill_id):
    bill = get_object_or_404(Bill, id=bill_id)

    # The payment QR is for customers only; staff have no customer profile and get a 404.
    customer = get_object_or_404(Customer, user=request.user)

    # Allow access only if this bill belongs to that customer.
    if bill.booking.car.customer_id != customer.id:
        return HttpResponseForbidden(
            "You are not allowed to access this bill's QR code."
        )

    upi_id = os.getenv("UPI_ID", "chaitra.sahukar@ptyes")

    upi_data = urlencode({
        "pa": upi_id,
        "pn": "Smart Car Service Station",
        "am": str(bill.total_amount),
        "cu": "INR",
        "tn": f"Car Service Bill {bill.id}",
    })

    upi_url = f"upi://pay?{upi_data}"

    qr = qrcode.make(upi_url)
    buffer = BytesIO()
    qr.save(buffer, format="PNG")

    qr_base64 = base64.b64encode(
        buffer.getvalue()
    ).decode()

    return render(
        request,
        "payment_qr.html",
        {
            "bill": bill,
            "upi_id": upi_id,
            "qr_code": qr_base64,
        },
    )


# =========================================================

# CUSTOMER REGISTRATION

# =========================================================

def customer_register(request):

    if request.user.is_authenticated:

        messages.info(request, "You are already logged in.")

        return redirect("home")

    if request.method == "POST":

        name = request.POST.get("name", "").strip()

        phone = request.POST.get("phone", "").strip()

        email = request.POST.get("email", "").strip().lower()

        address = request.POST.get("address", "").strip()

        requested_username = request.POST.get("username", "").strip()

        password = request.POST.get("password", "")

        confirm_password = request.POST.get("confirm_password", "")

        if not all([

            name,

            phone,

            email,

            address,

            requested_username,

            password,

            confirm_password,

        ]):

            messages.error(

                request,

                "Please fill in all required fields.",

            )

            return render(request, "register.html")

        try:

            validate_email(email)

        except ValidationError:

            messages.error(request, "Enter a valid email address.")

            return render(request, "register.html")

        if password != confirm_password:

            messages.error(request, "Passwords do not match.")

            return render(request, "register.html")

        try:

            validate_password(

                password,

                User(username=requested_username, email=email),

            )

        except ValidationError as error:

            for message in error.messages:

                messages.error(request, message)

            return render(request, "register.html")

        if Customer.objects.filter(phone=phone).exists():

            messages.error(

                request,

                "This phone number is already registered.",

            )

            return render(request, "register.html")

        if Customer.objects.filter(email__iexact=email).exists():

            messages.error(

                request,

                "This email address is already registered.",

            )

            return render(request, "register.html")

        # Keep the exact username the customer typed, so it is the one they log in with.
        username = requested_username
        if len(username) > 150:
            messages.error(request, "Username must be 150 characters or fewer.")
            return render(request, "register.html")

        if User.objects.filter(username__iexact=username).exists():
            messages.error(request, "This username is already taken. Please choose another.")
            return render(request, "register.html")

        try:

            with transaction.atomic():

                user = User.objects.create_user(

                    username=username,

                    email=email,

                    password=password,

                )

                Customer.objects.create(

                    user=user,

                    name=name,

                    phone=phone,

                    email=email,

                    address=address,

                )

            messages.success(

                request,

                "Registration Successful. Please log in with your email and password.",

            )

            return redirect("customer_login")

        except IntegrityError:

            messages.error(

                request,

                "Registration could not be completed. "

                "Please check your details and try again.",

            )

    return render(request, "register.html")

# =========================================================

# CUSTOMER LOGIN

# =========================================================



def _canonical_username(username):
    """Usernames are matched case-insensitively at login."""
    user = User.objects.filter(username__iexact=username).only("username").first()
    return user.username if user else username

def _authenticate_by_email(request, email, password):
    """Customers, admins and mechanics can sign in with their email address."""
    if not email:
        return None
    # Role checks stop someone registering another person's email as a username.
    accounts = User.objects.filter(
        Q(customer_profile__email__iexact=email)
        | Q(is_staff=True, username__iexact=email)
        | Q(is_staff=True, email__iexact=email)
        | Q(mechanic_profile__isnull=False, email__iexact=email)
    )
    # Admin-entered emails can repeat, so the password picks the account.
    for account in accounts:
        user = authenticate(request, username=account.username, password=password)
        if user is not None:
            return user
    return None


def customer_login(request):

    if request.user.is_authenticated:

        if request.user.is_staff:

            return redirect("admin_dashboard")

        if Customer.objects.filter(user=request.user).exists():

            return redirect("customer_dashboard")

        if hasattr(request.user, "mechanic_profile"):

            return redirect("mechanic_dashboard")

    if request.method == "POST":

        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        user = _authenticate_by_email(request, email, password)

        if user is not None:

            if user.is_staff:

                login(request, user)

                return redirect("admin_dashboard")

            if hasattr(user, "mechanic_profile") and not Customer.objects.filter(user=user).exists():

                login(request, user)

                return redirect("mechanic_dashboard")

            if not Customer.objects.filter(user=user).exists():

                messages.error(

                    request,

                    "No customer profile is linked to this account.",

                )

                return redirect("customer_login")

            login(request, user)

            return redirect("customer_dashboard")

        messages.error(request, "Invalid Login Details")

    return render(request, "customer_login.html")

# =========================================================
# ADMIN LOGIN
# =========================================================

def admin_login(request):
    next_url = request.GET.get("next", "")
    if not url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure(),
    ):
        next_url = "admin_dashboard"

    if is_admin(request.user):
        return redirect(next_url)

    if request.method == "POST":
        user = authenticate(
            request,
            username=_canonical_username(request.POST.get("username", "").strip()),
            password=request.POST.get("password", ""),
        )
        if user is not None and user.is_staff:
            login(request, user)
            return redirect(next_url)
        messages.error(request, "Invalid Administrator Login Details")

    return render(request, "admin_login.html")


# =========================================================

# CUSTOMER DASHBOARD + NOTIFICATIONS

# =========================================================

@login_required(login_url="/customer-login/")

def customer_dashboard(request):

    customer = get_object_or_404(

        Customer,

        user=request.user,

    )

    cars = Car.objects.filter(customer=customer)

    bookings = ServiceBooking.objects.filter(

        car__customer=customer

    ).select_related("car", "mechanic", "feedback").order_by("-booking_date")

    bills = Bill.objects.filter(

        booking__car__customer=customer

    )

    notifications = Notification.objects.filter(

        customer=customer

    )

    unread_notifications_count = notifications.filter(

        is_read=False

    ).count()

    return render(

        request,

        "customer_dashboard.html",

        {

            "customer": customer,

            "cars": cars,

            "bookings": bookings,

            "bills": bills,

            "notifications": notifications,

            "unread_notifications_count": unread_notifications_count,

        },

    )

@login_required(login_url="/customer-login/")

def customer_mark_notification_read(request, notification_id):

    if request.method != "POST":

        return redirect("customer_dashboard")

    customer = get_object_or_404(

        Customer,

        user=request.user,

    )

    # A customer can mark only their own notification as read.

    notification = get_object_or_404(

        Notification,

        id=notification_id,

        customer=customer,

    )

    notification.is_read = True

    notification.save(update_fields=["is_read"])

    messages.success(request, "Notification marked as read.")

    return redirect("customer_dashboard")

# =========================================================

# CUSTOMER LOGOUT

# =========================================================

def customer_logout(request):

    logout(request)

    return redirect("customer_login")

# =========================================================
# CUSTOMER EDIT PROFILE
# =========================================================

@login_required(login_url="/customer-login/")
def customer_edit_profile(request):
    customer = get_object_or_404(Customer, user=request.user)

    if request.method == "POST":
        for field in ["name", "phone", "email", "address"]:
            setattr(customer, field, request.POST.get(field, "").strip())
        customer.email = customer.email.lower()

        others = Customer.objects.exclude(id=customer.id)
        try:
            customer.full_clean()
            if others.filter(phone=customer.phone).exists():
                raise ValidationError("This phone number is already registered.")
            if others.filter(email__iexact=customer.email).exists():
                raise ValidationError("This email address is already registered.")
        except ValidationError as error:
            for message in error.messages:
                messages.error(request, message)
        else:
            with transaction.atomic():
                customer.save()
                request.user.email = customer.email
                request.user.save(update_fields=["email"])
            messages.success(request, "Your profile was updated successfully!")
            return redirect("customer_dashboard")

    return render(request, "customer_edit_profile.html", {"customer": customer})


# =========================================================

# CUSTOMER ADD VEHICLE

# =========================================================

@login_required(login_url="/customer-login/")

def customer_add_vehicle(request):

    customer = get_object_or_404(

        Customer,

        user=request.user,

    )

    if request.method == "POST":

        car_number = request.POST.get("car_number", "").strip()

        brand = request.POST.get("brand", "").strip()

        model = request.POST.get("model", "").strip()

        year = request.POST.get("year", "").strip()

        if not all([car_number, brand, model, year]):

            messages.error(

                request,

                "Please fill in all vehicle details.",

            )

            return render(request, "add_vehicle.html")

        if Car.objects.filter(car_number__iexact=car_number).exists():

            messages.error(

                request,

                "This vehicle registration number is already registered.",

            )

            return render(request, "add_vehicle.html")

        try:

            year_value = int(year)

            if year_value < 1886 or year_value > 2100:

                raise ValueError

        except ValueError:

            messages.error(

                request,

                "Please enter a valid vehicle year.",

            )

            return render(request, "add_vehicle.html")

        Car.objects.create(

            customer=customer,

            car_number=car_number,

            brand=brand,

            model=model,

            year=year_value,

        )

        messages.success(

            request,

            "Vehicle Added Successfully",

        )

        return redirect("customer_dashboard")

    return render(request, "add_vehicle.html")

# =========================================================

# CUSTOMER BOOK SERVICE

# =========================================================

@login_required(login_url="/customer-login/")

def book_service(request):

    customer = get_object_or_404(

        Customer,

        user=request.user,

    )

    cars = Car.objects.filter(customer=customer)

    if request.method == "POST":

        car_id = request.POST.get("car")

        service_type = request.POST.get("service_type", "").strip()

        booking_date = request.POST.get("booking_date", "").strip()

        description = request.POST.get("description", "").strip()

        if not all([car_id, service_type, booking_date]):

            messages.error(

                request,

                "Please fill in all required fields.",

            )

            return render(

                request,

                "book_service.html",

                {"cars": cars},

            )

        # Only allow selecting one of this customer's vehicles.

        car = get_object_or_404(cars, id=car_id)

        try:

            selected_date = date.fromisoformat(booking_date)

            if selected_date < date.today():

                messages.error(

                    request,

                    "Please select today or a future date.",

                )

                return render(

                    request,

                    "book_service.html",

                    {"cars": cars},

                )

        except ValueError:

            messages.error(

                request,

                "Please enter a valid booking date.",

            )

            return render(

                request,

                "book_service.html",

                {"cars": cars},

            )

        allowed_services = [

            "General Service",

            "Oil Change",

            "Engine Repair",

            "Brake Service",

            "AC Repair",

            "Wheel Alignment",

        ]

        if service_type not in allowed_services:

            messages.error(request, "Please select a valid service.")

            return render(

                request,

                "book_service.html",

                {"cars": cars},

            )

        booking = ServiceBooking.objects.create(

            car=car,

            service_type=service_type,

            booking_date=selected_date,

            description=description,

            status="Pending",

        )

        Notification.objects.create(

            customer=customer,

            message=(

                f"Your {booking.service_type} booking for "

                f"{booking.car.car_number} has been created successfully. "

                f"Current status: {booking.status}."

            ),

        )

        messages.success(

            request,

            "Service Booked Successfully",

        )

        return redirect("customer_dashboard")

    return render(

        request,

        "book_service.html",

        {"cars": cars},

    )

# =========================================================

# CUSTOMER CANCEL BOOKING

# =========================================================

@login_required(login_url="/customer-login/")

def customer_cancel_booking(request, booking_id):

    if request.method != "POST":

        return redirect("customer_dashboard")

    customer = get_object_or_404(

        Customer,

        user=request.user,

    )

    booking = get_object_or_404(

        ServiceBooking,

        id=booking_id,

        car__customer=customer,

    )

    if booking.status != "Pending":

        messages.error(

            request,

            "Only Pending bookings can be cancelled.",

        )

        return redirect("customer_dashboard")

    booking.status = "Cancelled"

    booking.save(update_fields=["status"])

    Notification.objects.create(

        customer=customer,

        message=(

            f"Your {booking.service_type} booking for "

            f"{booking.car.car_number} has been cancelled."

        ),

    )

    messages.success(

        request,

        "Your service booking has been cancelled successfully.",

    )

    return redirect("customer_dashboard")

# =========================================================

# CUSTOMER RESCHEDULE BOOKING

# =========================================================

@login_required(login_url="/customer-login/")

def customer_reschedule_booking(request, booking_id):

    customer = get_object_or_404(

        Customer,

        user=request.user,

    )

    booking = get_object_or_404(

        ServiceBooking,

        id=booking_id,

        car__customer=customer,

    )

    if booking.status != "Pending":

        messages.error(

            request,

            "Only Pending bookings can be rescheduled.",

        )

        return redirect("customer_dashboard")

    if request.method == "POST":

        new_date = request.POST.get("booking_date", "").strip()

        if not new_date:

            messages.error(request, "Please select a new booking date.")

            return redirect(

                "customer_reschedule_booking",

                booking_id=booking.id,

            )

        try:

            selected_date = date.fromisoformat(new_date)

        except ValueError:

            messages.error(request, "Please enter a valid date.")

            return redirect(

                "customer_reschedule_booking",

                booking_id=booking.id,

            )

        if selected_date < date.today():

            messages.error(

                request,

                "You cannot select a date in the past.",

            )

            return redirect(

                "customer_reschedule_booking",

                booking_id=booking.id,

            )

        old_date = booking.booking_date

        booking.booking_date = selected_date

        booking.save(update_fields=["booking_date"])

        if old_date != selected_date:

            Notification.objects.create(

                customer=customer,

                message=(

                    f"Your {booking.service_type} booking for "

                    f"{booking.car.car_number} has been rescheduled "

                    f"from {old_date} to {selected_date}."

                ),

            )

        messages.success(

            request,

            "Your service booking has been rescheduled successfully!",

        )

        return redirect("customer_dashboard")

    return render(

        request,

        "customer_reschedule_booking.html",

        {

            "customer": customer,

            "booking": booking,

            "today": date.today(),

        },

    )

# =========================================================

# MECHANIC LOGIN

# =========================================================

def mechanic_login(request):

    if request.user.is_authenticated:

        if hasattr(request.user, "mechanic_profile"):

            return redirect("mechanic_dashboard")

        if request.user.is_staff:

            return redirect("admin_dashboard")

        return redirect("home")

    if request.method == "POST":

        username = _canonical_username(request.POST.get("username", "").strip())

        password = request.POST.get("password", "")

        user = authenticate(

            request,

            username=username,

            password=password,

        )

        if user is not None:

            if user.is_staff:

                messages.error(

                    request,

                    "Please use the administrator login page.",

                )

            elif hasattr(user, "mechanic_profile"):

                login(request, user)

                return redirect("mechanic_dashboard")

            else:

                messages.error(

                    request,

                    "This account is not linked to a mechanic.",

                )

        else:

            messages.error(

                request,

                "Invalid username or password.",

            )

    return render(request, "mechanic_login.html")

# =========================================================

# MECHANIC DASHBOARD

# =========================================================

@login_required

def mechanic_dashboard(request):

    if request.user.is_staff:

        return redirect("admin_dashboard")

    if not hasattr(request.user, "mechanic_profile"):

        messages.error(

            request,

            "You are not registered as a mechanic.",

        )

        return redirect("mechanic_login")

    mechanic = request.user.mechanic_profile

    bookings = ServiceBooking.objects.filter(

        mechanic=mechanic

    ).select_related(

        "car",

        "car__customer",

    ).order_by("-booking_date")

    return render(

        request,

        "mechanic_dashboard.html",

        {

            "mechanic": mechanic,

            "bookings": bookings,

        },

    )

# =========================================================

# MECHANIC LOGOUT

# =========================================================

@login_required

def mechanic_logout(request):

    if not hasattr(request.user, "mechanic_profile"):

        return redirect("home")

    logout(request)

    return redirect("mechanic_login")

# =========================================================

# MECHANIC UPDATE BOOKING STATUS

# =========================================================

@login_required

def update_service_status(request, booking_id):

    if request.method != "POST":

        return redirect("mechanic_dashboard")

    if request.user.is_staff:

        return redirect("admin_dashboard")

    if not hasattr(request.user, "mechanic_profile"):

        messages.error(

            request,

            "You are not registered as a mechanic.",

        )

        return redirect("mechanic_login")

    mechanic = request.user.mechanic_profile

    # A mechanic can update only bookings assigned to them.

    booking = get_object_or_404(

        ServiceBooking,

        id=booking_id,

        mechanic=mechanic,

    )

    # Cancelled bookings, and completed ones already billed, are closed.
    if booking.status == "Cancelled" or (
        booking.status == "Completed"
        and Bill.objects.filter(booking=booking).exists()
    ):

        messages.error(

            request,

            "This booking can no longer be updated.",

        )

        return redirect("mechanic_dashboard")

    new_status = request.POST.get("status", "").strip()

    allowed_statuses = [

        "Pending",

        "In Progress",

        "Completed",

    ]

    if new_status in allowed_statuses:

        old_status = booking.status

        booking.status = new_status

        booking.save(update_fields=["status"])

        if old_status != new_status:

            Notification.objects.create(

                customer=booking.car.customer,

                message=(

                    f"Your {booking.service_type} booking for "

                    f"{booking.car.car_number} changed from "

                    f"{old_status} to {new_status}."

                ),

            )

        messages.success(

            request,

            "Status Updated Successfully",

        )

    else:

        messages.error(request, "Please select a valid status.")

    return redirect("mechanic_dashboard")

# =========================================================

# CUSTOMER VIEW BILL

# =========================================================

@login_required(login_url="/customer-login/")

def customer_view_bill(request, bill_id):

    customer = get_object_or_404(

        Customer,

        user=request.user,

    )

    bill = get_object_or_404(

        Bill,

        id=bill_id,

        booking__car__customer=customer,

    )

    return render(

        request,

        "customer_bill.html",

        {"bill": bill},

    )


# =========================================================
# GPS TRACKING (PICKUP AND DELIVERY)
# =========================================================

# A position older than this is not shown, so a closed phone stops sharing by itself.
LOCATION_LIFETIME = timedelta(minutes=2)


@login_required
@require_POST
def share_location(request, booking_id):
    booking = get_object_or_404(
        ServiceBooking.objects.exclude(status="Cancelled"),
        id=booking_id,
        mechanic__user=request.user,
    )

    if "stop" in request.POST:
        VehicleLocation.objects.filter(booking=booking).delete()
        return JsonResponse({"sharing": False})

    try:
        latitude = float(request.POST.get("latitude", ""))
        longitude = float(request.POST.get("longitude", ""))
    except ValueError:
        return JsonResponse({"error": "Invalid location."}, status=400)

    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        return JsonResponse({"error": "Invalid location."}, status=400)

    VehicleLocation.objects.update_or_create(
        booking=booking,
        defaults={"latitude": latitude, "longitude": longitude},
    )
    return JsonResponse({"sharing": True})


@login_required(login_url="/customer-login/")
def vehicle_locations(request):
    locations = VehicleLocation.objects.filter(
        booking__car__customer__user=request.user,
        updated_at__gte=timezone.now() - LOCATION_LIFETIME,
    ).exclude(
        booking__status="Cancelled",
    ).select_related("booking__car", "booking__mechanic")

    return JsonResponse({"locations": [
        {
            "booking": location.booking_id,
            "car": location.booking.car.car_number,
            "mechanic": location.booking.mechanic.name if location.booking.mechanic else "",
            "latitude": location.latitude,
            "longitude": location.longitude,
            "seconds_ago": int((timezone.now() - location.updated_at).total_seconds()),
        }
        for location in locations
    ]})


# =========================================================
# CUSTOMER RATING AND FEEDBACK
# =========================================================

@login_required(login_url="/customer-login/")
def rate_service(request, booking_id):
    booking = get_object_or_404(
        ServiceBooking,
        id=booking_id,
        car__customer__user=request.user,
    )

    if booking.status != "Completed":
        messages.error(request, "You can rate a service after it is completed.")
        return redirect("customer_dashboard")

    feedback = Feedback.objects.filter(booking=booking).first() or Feedback(booking=booking)

    if request.method == "POST":
        rating = request.POST.get("rating", "")
        feedback.rating = int(rating) if rating in ["1", "2", "3", "4", "5"] else None
        feedback.comment = request.POST.get("comment", "").strip()

        if feedback.rating is None:
            messages.error(request, "Please choose a rating from 1 to 5 stars.")
        elif len(feedback.comment) > 500:
            messages.error(request, "Please keep your feedback under 500 characters.")
        else:
            Feedback.objects.update_or_create(
                booking=booking,
                defaults={"rating": feedback.rating, "comment": feedback.comment},
            )
            messages.success(request, "Thank you! Your feedback has been saved.")
            return redirect("customer_dashboard")

    return render(
        request,
        "rate_service.html",
        {"booking": booking, "feedback": feedback, "ratings": range(1, 6)},
    )
