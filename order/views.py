from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import RentalOrder
from product.models import Car, CustomerCar


@login_required
def my_orders_view(request):
    """Customer view - see all their orders"""
    orders = RentalOrder.objects.filter(customer=request.user).order_by('-created_at')
    
    context = {
        'orders': orders
    }
    
    return render(request, 'order/my_orders.html', context)


@login_required
def order_detail_view(request, order_id):
    """View detailed order information"""
    order = get_object_or_404(RentalOrder, id=order_id, customer=request.user)
    
    context = {
        'order': order
    }
    
    return render(request, 'order/order_detail.html', context)


@login_required
def process_payment_view(request, order_id):
    """Process payment for an order"""
    order = get_object_or_404(RentalOrder, id=order_id, customer=request.user)
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method', 'card')
        
        # Generate dummy transaction ID
        import random
        import string
        transaction_id = 'TXN' + ''.join(random.choices(string.digits, k=12))
        
        # Update order
        order.payment_status = True
        order.payment_method = payment_method
        order.payment_date = timezone.now()
        order.transaction_id = transaction_id
        order.status = 'confirmed'
        order.save()
        
        messages.success(request, f'✅ Payment Successful! Order #{order.order_number} is confirmed!')
        return redirect('order:my_orders')
    
    context = {
        'order': order
    }
    
    return render(request, 'order/payment.html', context)


@login_required
def my_rental_requests_view(request):
    """Provider view - see rental requests for their cars"""
    rental_requests = RentalOrder.objects.filter(
        customer_car__owner=request.user,
        status='pending'
    ).order_by('-created_at')
    
    context = {
        'rental_requests': rental_requests
    }
    
    return render(request, 'order/rental_requests.html', context)


@login_required
def provider_accept_order(request, order_id):
    """Provider accepts an order"""
    order = get_object_or_404(RentalOrder, id=order_id, customer_car__owner=request.user)
    order.status = 'provider_accepted'
    order.save()
    
    messages.success(request, f'✅ Order accepted! Customer can now proceed with payment.')
    return redirect('order:my_rental_requests')


@login_required
def provider_reject_order(request, order_id):
    """Provider rejects an order"""
    order = get_object_or_404(RentalOrder, id=order_id, customer_car__owner=request.user)
    
    if request.method == 'POST':
        provider_notes = request.POST.get('provider_notes', '')
        order.status = 'provider_rejected'
        order.provider_notes = provider_notes
        order.save()
        
        messages.success(request, 'Order has been rejected.')
        return redirect('order:my_rental_requests')
    
    context = {
        'order': order
    }
    
    return render(request, 'order/reject_order.html', context)


@login_required
def admin_pending_orders_view(request):
    """Admin view to see all pending rental orders"""
    from django.contrib.auth.decorators import user_passes_test
    
    # Check if user is staff or superuser
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('accounts:home')
    
    pending_orders = RentalOrder.objects.filter(status='pending').order_by('-created_at')
    
    context = {
        'pending_orders': pending_orders
    }
    
    return render(request, 'order/admin_pending_orders.html', context)


@login_required
def admin_approve_order(request, order_id):
    """Admin approves an order"""
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'You do not have permission.')
        return redirect('accounts:home')
    
    order = get_object_or_404(RentalOrder, id=order_id)
    order.status = 'provider_accepted'
    order.save()
    
    messages.success(request, f'✅ Order #{order.order_number} approved! Customer can now proceed with payment.')
    return redirect('order:admin_pending_orders')


@login_required
def admin_reject_order(request, order_id):
    """Admin rejects an order"""
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'You do not have permission.')
        return redirect('accounts:home')
    
    order = get_object_or_404(RentalOrder, id=order_id)
    
    if request.method == 'POST':
        provider_notes = request.POST.get('provider_notes', '')
        order.status = 'provider_rejected'
        order.provider_notes = provider_notes
        order.save()
        
        messages.success(request, f'Order #{order.order_number} has been rejected.')
        return redirect('order:admin_pending_orders')
    
    context = {
        'order': order
    }
    
    return render(request, 'order/admin_reject_order.html', context)
