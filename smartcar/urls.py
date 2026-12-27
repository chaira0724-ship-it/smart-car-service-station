from django.contrib import admin
from django.urls import path
from service import views

from service.views import (
    home,
    customers,
    add_customer,
    edit_customer,
    cars,
    add_car,
    edit_car,
    bookings,
    add_booking,
    edit_booking,
    mechanics,
    add_mechanic,
    edit_mechanic,
    bills,
    add_bill,
    edit_bill,
    admin_dashboard
)

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', home, name='home'),
    path("admin-login/", views.admin_login, name="admin_login"),
    path("register/", views.customer_register, name="customer_register"),
    path("customer-login/", views.customer_login, name="customer_login"),
    path("customer-dashboard/", views.customer_dashboard, name="customer_dashboard"),
    path("customer-notification/<int:notification_id>/read/",views.customer_mark_notification_read,name="customer_mark_notification_read"),
    path("customer-cancel-booking/<int:booking_id>/",views.customer_cancel_booking,name="customer_cancel_booking"),
    path("customer-reschedule-booking/<int:booking_id>/",views.customer_reschedule_booking,name="customer_reschedule_booking"),
    path("mechanic-login/",views.mechanic_login,name="mechanic_login"),
    path("mechanic-dashboard/",views.mechanic_dashboard, name="mechanic_dashboard"),
    path("mechanic-logout/", views.mechanic_logout, name="mechanic_logout"),
    path("update-status/<int:booking_id>/",views.update_service_status,name="update_service_status"),
    path("share-location/<int:booking_id>/", views.share_location, name="share_location"),
    path("vehicle-locations/", views.vehicle_locations, name="vehicle_locations"),
    path("rate-service/<int:booking_id>/", views.rate_service, name="rate_service"),


    path("customer-logout/", views.customer_logout, name="customer_logout"),
    path("customer-edit-profile/", views.customer_edit_profile, name="customer_edit_profile"),
    path("customer-add-vehicle/",views.customer_add_vehicle,name="customer_add_vehicle"),
    path("customer-book-service/",views.book_service,name="book_service"),

    path('dashboard/', admin_dashboard, name='admin_dashboard'),

    path('customers/', customers, name='customers'),
    path('customers/add/', add_customer, name='add_customer'),
    path('customers/edit/<int:customer_id>/', edit_customer, name='edit_customer'),
    path("customer-bill/<int:bill_id>/",views.customer_view_bill,name="customer_view_bill"),

    path('cars/', cars, name='cars'),
    path('cars/add/', add_car, name='add_car'),
    path('cars/edit/<int:car_id>/', edit_car, name='edit_car'),

    path('bookings/', bookings, name='bookings'),
    path('bookings/add/', add_booking, name='add_booking'),
    path('bookings/edit/<int:booking_id>/', edit_booking, name='edit_booking'),

    path('mechanics/', mechanics, name='mechanics'),
    path('mechanics/add/', add_mechanic, name='add_mechanic'),
    path('mechanics/edit/<int:mechanic_id>/', edit_mechanic, name='edit_mechanic'),

    path('bills/', bills, name='bills'),
    path('bills/add/', add_bill, name='add_bill'),
    path('bills/edit/<int:bill_id>/', edit_bill, name='edit_bill'),

    path("payment-qr/<int:bill_id>/", views.payment_qr, name="payment_qr"),
]
