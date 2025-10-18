from django.urls import path
from . import views

app_name = 'product'

urlpatterns = [
    # Car listing and detail views
    path('cars/', views.car_list_view, name='car_list'),
    path('cars/<int:car_id>/', views.car_detail_view, name='car_detail'),
    path('featured/', views.featured_cars_view, name='featured_cars'),
    
    # Car management views
    path('cars/add/', views.add_car_view, name='add_car'),
    path('cars/edit/<int:car_id>/', views.edit_car_view, name='edit_car'),
    
    # Customer provide car
    path('provide-car/', views.provide_car_view, name='provide_car'),
    path('my-cars/', views.my_cars_view, name='my_cars'),
    
    # Car rental/booking
    path('rent/<int:car_id>/', views.rent_car_view, name='rent_car'),
    path('rent-customer-car/<int:car_id>/', views.rent_car_view, {'car_type': 'customer'}, name='rent_customer_car'),
    path('my-rentals/', views.my_rentals_view, name='my_rentals'),
    
    # Admin approval views
    path('pending-cars/', views.pending_cars_view, name='pending_cars'),
    path('approve-car/<int:car_id>/', views.approve_car_view, name='approve_car'),
    path('reject-car/<int:car_id>/', views.reject_car_view, name='reject_car'),
    path('pending-rentals/', views.pending_rentals_view, name='pending_rentals'),
    path('approve-rental/<int:rental_id>/', views.approve_rental_view, name='approve_rental'),
    path('reject-rental/<int:rental_id>/', views.reject_rental_view, name='reject_rental'),
    
    # Provider rental request management
    path('my-rental-requests/', views.my_rental_requests_view, name='my_rental_requests'),
    path('provider-accept/<int:rental_id>/', views.provider_accept_rental, name='provider_accept_rental'),
    path('provider-reject/<int:rental_id>/', views.provider_reject_rental, name='provider_reject_rental'),
    
    # Customer orders and payment
    path('my-orders/', views.my_orders_view, name='my_orders'),
    path('payment/<int:rental_id>/', views.process_payment_view, name='process_payment'),
]
