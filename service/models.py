
from django.db import models
from django.contrib.auth.models import User


class Customer(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="customer_profile"
    )
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    address = models.TextField()

    def __str__(self):
        return self.name


class Car(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    car_number = models.CharField(max_length=20, unique=True)
    brand = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    year = models.IntegerField()

    def __str__(self):
        return f"{self.brand} {self.model} - {self.car_number}"


class ServiceBooking(models.Model):
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    service_type = models.CharField(max_length=100)
    booking_date = models.DateField()
    status = models.CharField(max_length=30, default="Pending")
    description = models.TextField(blank=True)
    mechanic = models.ForeignKey(
        "Mechanic",
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.car.car_number} - {self.service_type}"


class Mechanic(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="mechanic_profile"
    )
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    specialization = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Bill(models.Model):
    booking = models.OneToOneField(
        ServiceBooking,
        on_delete=models.CASCADE
    )
    service_charge = models.DecimalField(max_digits=10, decimal_places=2)
    parts_charge = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(max_length=30, default="Unpaid")

    def __str__(self):
        return f"Bill - {self.booking.car.car_number}"


class Notification(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="notifications"
    )
    message = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.customer.name} - {self.message}"


class VehicleLocation(models.Model):
    """Latest GPS position of a car during pickup or delivery, sent from the mechanic's phone."""
    booking = models.OneToOneField(ServiceBooking, on_delete=models.CASCADE)
    latitude = models.FloatField()
    longitude = models.FloatField()
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Location - {self.booking.car.car_number}"


class Feedback(models.Model):
    """A customer's star rating and comment for a completed service."""
    booking = models.OneToOneField(ServiceBooking, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(choices=[(n, "★" * n + "☆" * (5 - n)) for n in range(1, 6)])
    comment = models.TextField(max_length=500, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Feedback"

    def __str__(self):
        return f"{self.booking.car.car_number} - {self.rating}/5"
