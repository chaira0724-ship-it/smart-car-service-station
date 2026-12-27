from django.contrib import admin
from .models import Customer, Car, ServiceBooking, Mechanic, Bill, Notification, Feedback


# =====================================================
# CUSTOMER ADMIN
# =====================================================

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'phone',
        'email',
        'address',
    )

    search_fields = (
        'name',
        'phone',
        'email',
    )


# =====================================================
# VEHICLE ADMIN
# =====================================================

@admin.register(Car)
class CarAdmin(admin.ModelAdmin):

    list_display = (
        'car_number',
        'customer',
        'brand',
        'model',
        'year',
    )

    search_fields = (
        'car_number',
        'brand',
        'model',
        'customer__name',
    )

    list_filter = (
        'brand',
        'year',
    )


# =====================================================
# SERVICE BOOKING ADMIN
# =====================================================

@admin.register(ServiceBooking)
class ServiceBookingAdmin(admin.ModelAdmin):

    list_display = (
        'car',
        'service_type',
        'booking_date',
        'status',
        'description',
    )

    search_fields = (
        'car__car_number',
        'car__customer__name',
        'service_type',
        'description',
    )

    list_filter = (
        'status',
        'service_type',
        'booking_date',
    )

    date_hierarchy = 'booking_date'


# =====================================================
# MECHANIC ADMIN
# =====================================================

@admin.register(Mechanic)
class MechanicAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'phone',
        'specialization',
    )

    search_fields = (
        'name',
        'phone',
        'specialization',
    )

    list_filter = (
        'specialization',
    )


# =====================================================
# BILL ADMIN
# =====================================================

@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):

    list_display = (
        'booking',
        'service_charge',
        'parts_charge',
        'total_amount',
        'payment_status',
    )

    search_fields = (
        'booking__car__car_number',
        'booking__car__customer__name',
        'booking__service_type',
    )

    list_filter = (
        'payment_status',
    )


# =====================================================
# ADMIN BRANDING
# =====================================================

admin.site.site_header = "🚗 Smart Car Service Station"

admin.site.site_title = "Smart Car Service Admin"

admin.site.index_title = "Smart Car Service Administration"

from .models import Notification

admin.site.register(Notification)


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):

    list_display = ('booking', 'rating', 'comment', 'updated_at')

    list_filter = ('rating',)
