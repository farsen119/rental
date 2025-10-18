from django.db import models
from accounts.models import User
from product.models import Car, CustomerCar


class RentalOrder(models.Model):
    """Model for rental orders"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending Provider Approval'),
        ('provider_accepted', 'Provider Accepted'),
        ('provider_rejected', 'Provider Rejected'),
        ('payment_pending', 'Payment Pending'),
        ('paid', 'Paid'),
        ('confirmed', 'Confirmed'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('card', 'Credit/Debit Card'),
        ('paypal', 'PayPal'),
        ('cash', 'Cash'),
    ]
    
    # Order identification
    order_number = models.CharField(max_length=20, unique=True, help_text="Unique order number")
    
    # Customer and car
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rental_orders')
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='rental_orders', null=True, blank=True)
    customer_car = models.ForeignKey(CustomerCar, on_delete=models.CASCADE, related_name='rental_orders', null=True, blank=True)
    
    # Rental period
    start_date = models.DateField()
    end_date = models.DateField()
    days = models.PositiveIntegerField()
    
    # Pricing
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Locations
    pickup_location = models.CharField(max_length=200)
    dropoff_location = models.CharField(max_length=200)
    
    # Status and approvals
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    provider_notes = models.TextField(blank=True, help_text="Provider notes")
    
    # Payment details
    payment_status = models.BooleanField(default=False)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHOD_CHOICES, null=True, blank=True)
    payment_date = models.DateTimeField(null=True, blank=True)
    transaction_id = models.CharField(max_length=100, blank=True, help_text="Payment transaction ID")
    
    # Additional information
    customer_notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Rental Order'
        verbose_name_plural = 'Rental Orders'
    
    def __str__(self):
        car_name = self.car.full_name if self.car else self.customer_car.full_name
        return f"Order #{self.order_number} - {self.customer.username} - {car_name}"
    
    @property
    def car_info(self):
        """Get car information"""
        return self.car if self.car else self.customer_car
    
    @property
    def is_customer_car(self):
        """Check if this is a customer car rental"""
        return self.customer_car is not None
    
    @property
    def provider(self):
        """Get the car provider/owner"""
        if self.customer_car:
            return self.customer_car.owner
        return None
    
    def generate_order_number(self):
        """Generate unique order number"""
        import random
        import string
        return 'ORD' + ''.join(random.choices(string.digits, k=10))
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = self.generate_order_number()
        super().save(*args, **kwargs)
