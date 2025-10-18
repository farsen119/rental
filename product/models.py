from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Car(models.Model):
    """Car rental product model"""
    
    TRANSMISSION_CHOICES = [
        ('manual', 'Manual'),
        ('automatic', 'Automatic'),
    ]
    
    FUEL_TYPE_CHOICES = [
        ('petrol', 'Petrol'),
        ('diesel', 'Diesel'),
        ('electric', 'Electric'),
        ('hybrid', 'Hybrid'),
    ]
    
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('rented', 'Rented'),
        ('maintenance', 'Under Maintenance'),
        ('unavailable', 'Unavailable'),
    ]
    
    # Basic Information
    make = models.CharField(max_length=50, help_text="Car manufacturer (e.g., Toyota, Honda)")
    model = models.CharField(max_length=50, help_text="Car model (e.g., Camry, Civic)")
    year = models.PositiveIntegerField(
        validators=[MinValueValidator(1990), MaxValueValidator(2025)],
        help_text="Manufacturing year"
    )
    
    # Vehicle Details
    color = models.CharField(max_length=30, help_text="Car color")
    license_plate = models.CharField(max_length=20, unique=True, help_text="License plate number")
    vin_number = models.CharField(max_length=17, unique=True, help_text="Vehicle Identification Number")
    
    # Technical Specifications
    engine_capacity = models.DecimalField(max_digits=3, decimal_places=1, help_text="Engine capacity in liters")
    fuel_type = models.CharField(max_length=10, choices=FUEL_TYPE_CHOICES, default='petrol')
    transmission = models.CharField(max_length=10, choices=TRANSMISSION_CHOICES, default='automatic')
    seating_capacity = models.PositiveIntegerField(
        validators=[MinValueValidator(2), MaxValueValidator(8)],
        help_text="Number of seats"
    )
    mileage = models.PositiveIntegerField(help_text="Current mileage in kilometers")
    
    # Rental Information
    daily_rate = models.DecimalField(
        max_digits=8, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        help_text="Daily rental rate in USD"
    )
    weekly_rate = models.DecimalField(
        max_digits=8, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        help_text="Weekly rental rate in USD"
    )
    monthly_rate = models.DecimalField(
        max_digits=8, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        help_text="Monthly rental rate in USD"
    )
    
    # Status and Availability
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='available')
    is_featured = models.BooleanField(default=False, help_text="Featured car on homepage")
    is_active = models.BooleanField(default=True, help_text="Car is active for rental")
    
    # Images
    main_image = models.ImageField(upload_to='cars/main/', help_text="Main car image")
    image_2 = models.ImageField(upload_to='cars/gallery/', blank=True, null=True)
    image_3 = models.ImageField(upload_to='cars/gallery/', blank=True, null=True)
    image_4 = models.ImageField(upload_to='cars/gallery/', blank=True, null=True)
    
    # Additional Information
    description = models.TextField(help_text="Detailed car description")
    features = models.TextField(help_text="Car features and amenities", blank=True)
    insurance_coverage = models.TextField(help_text="Insurance coverage details", blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Car'
        verbose_name_plural = 'Cars'
    
    def __str__(self):
        return f"{self.year} {self.make} {self.model} - {self.license_plate}"
    
    @property
    def full_name(self):
        """Return full car name"""
        return f"{self.year} {self.make} {self.model}"
    
    @property
    def is_available(self):
        """Check if car is available for rental"""
        return self.status == 'available' and self.is_active
    
    def get_daily_rate_display(self):
        """Return formatted daily rate"""
        return f"${self.daily_rate}/day"
    
    def get_weekly_rate_display(self):
        """Return formatted weekly rate"""
        return f"${self.weekly_rate}/week"
    
    def get_monthly_rate_display(self):
        """Return formatted monthly rate"""
        return f"${self.monthly_rate}/month"


class CarCategory(models.Model):
    """Car category model for organizing cars"""
    
    name = models.CharField(max_length=50, unique=True, help_text="Category name (e.g., Economy, Luxury)")
    description = models.TextField(help_text="Category description")
    icon = models.CharField(max_length=50, blank=True, help_text="Font Awesome icon class")
    
    class Meta:
        verbose_name = 'Car Category'
        verbose_name_plural = 'Car Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class CarFeature(models.Model):
    """Car features model"""
    
    name = models.CharField(max_length=100, unique=True, help_text="Feature name (e.g., GPS, Bluetooth)")
    icon = models.CharField(max_length=50, blank=True, help_text="Font Awesome icon class")
    description = models.TextField(blank=True, help_text="Feature description")
    
    class Meta:
        verbose_name = 'Car Feature'
        verbose_name_plural = 'Car Features'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class CustomerCar(models.Model):
    """Model for cars provided by customers for rental"""
    
    from accounts.models import User
    
    APPROVAL_STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    # Owner information
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='provided_cars')
    
    # Extends from main Car fields
    make = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    year = models.PositiveIntegerField()
    color = models.CharField(max_length=30)
    license_plate = models.CharField(max_length=20, unique=True)
    vin_number = models.CharField(max_length=17, unique=True)
    
    # Technical specs
    engine_capacity = models.DecimalField(max_digits=3, decimal_places=1)
    fuel_type = models.CharField(max_length=10, choices=Car.FUEL_TYPE_CHOICES)
    transmission = models.CharField(max_length=10, choices=Car.TRANSMISSION_CHOICES)
    seating_capacity = models.PositiveIntegerField()
    mileage = models.PositiveIntegerField()
    
    # Rental pricing set by customer
    daily_rate = models.DecimalField(max_digits=8, decimal_places=2)
    weekly_rate = models.DecimalField(max_digits=8, decimal_places=2)
    monthly_rate = models.DecimalField(max_digits=8, decimal_places=2)
    
    # Images
    main_image = models.ImageField(upload_to='customer_cars/main/')
    image_2 = models.ImageField(upload_to='customer_cars/gallery/', blank=True, null=True)
    image_3 = models.ImageField(upload_to='customer_cars/gallery/', blank=True, null=True)
    image_4 = models.ImageField(upload_to='customer_cars/gallery/', blank=True, null=True)
    
    # Additional info
    description = models.TextField()
    features = models.TextField(blank=True)
    
    # Approval and status
    approval_status = models.CharField(max_length=15, choices=APPROVAL_STATUS_CHOICES, default='pending')
    is_available = models.BooleanField(default=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_customer_cars')
    admin_notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Customer Provided Car'
        verbose_name_plural = 'Customer Provided Cars'
    
    def __str__(self):
        return f"{self.year} {self.make} {self.model} - {self.owner.username}"
    
    @property
    def full_name(self):
        return f"{self.year} {self.make} {self.model}"


class CarRental(models.Model):
    """Model for car rental bookings"""
    
    from accounts.models import User
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('provider_accepted', 'Provider Accepted'),
        ('provider_rejected', 'Provider Rejected'),
        ('payment_pending', 'Payment Pending'),
        ('confirmed', 'Confirmed'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rentals')
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='rentals', null=True, blank=True)
    customer_car = models.ForeignKey(CustomerCar, on_delete=models.CASCADE, related_name='rentals', null=True, blank=True)
    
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
    
    # Status and provider actions
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    provider_notes = models.TextField(blank=True, help_text="Provider notes for acceptance/rejection")
    payment_status = models.BooleanField(default=False, help_text="Payment completed")
    payment_date = models.DateTimeField(null=True, blank=True, help_text="Payment completion date")
    notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Car Rental'
        verbose_name_plural = 'Car Rentals'
    
    def __str__(self):
        car_name = self.car.full_name if self.car else self.customer_car.full_name
        return f"{self.customer.username} - {car_name} - {self.start_date}"
    
    @property
    def car_info(self):
        """Get car information"""
        return self.car if self.car else self.customer_car
