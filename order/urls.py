from django.urls import path
from . import views

app_name = 'order'

urlpatterns = [
    # Customer order views
    path('my-orders/', views.my_orders_view, name='my_orders'),
    path('order/<int:order_id>/', views.order_detail_view, name='order_detail'),
    path('payment/<int:order_id>/', views.process_payment_view, name='process_payment'),
    
    # Provider views
    path('rental-requests/', views.my_rental_requests_view, name='my_rental_requests'),
    path('accept/<int:order_id>/', views.provider_accept_order, name='provider_accept'),
    path('reject/<int:order_id>/', views.provider_reject_order, name='provider_reject'),
    
    # Admin views
    path('admin/pending/', views.admin_pending_orders_view, name='admin_pending_orders'),
    path('admin/approve/<int:order_id>/', views.admin_approve_order, name='admin_approve'),
    path('admin/reject/<int:order_id>/', views.admin_reject_order, name='admin_reject'),
]
