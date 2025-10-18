from django.contrib import admin
from django.utils.html import format_html
from .models import Car, CarCategory, CarFeature, CustomerCar, CarRental


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    """Car admin interface"""
    
    list_display = ('full_name', 'license_plate', 'year', 'make', 'model', 'status', 'daily_rate', 'is_featured', 'is_active', 'car_image_preview')
    list_filter = ('status', 'is_featured', 'is_active', 'make', 'year', 'fuel_type', 'transmission', 'created_at')
    search_fields = ('make', 'model', 'license_plate', 'vin_number', 'color')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('make', 'model', 'year', 'color', 'license_plate', 'vin_number')
        }),
        ('Technical Specifications', {
            'fields': ('engine_capacity', 'fuel_type', 'transmission', 'seating_capacity', 'mileage')
        }),
        ('Rental Rates', {
            'fields': ('daily_rate', 'weekly_rate', 'monthly_rate')
        }),
        ('Status & Availability', {
            'fields': ('status', 'is_featured', 'is_active')
        }),
        ('Images', {
            'fields': ('main_image', 'image_2', 'image_3', 'image_4')
        }),
        ('Additional Information', {
            'fields': ('description', 'features', 'insurance_coverage'),
            'classes': ('wide',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def car_image_preview(self, obj):
        """Display car image preview in admin list"""
        if obj.main_image:
            return format_html(
                '<img src="{}" width="50" height="50" style="border-radius: 5px; object-fit: cover;" />',
                obj.main_image.url
            )
        return format_html('<i class="fas fa-car" style="font-size: 24px; color: #ccc;"></i>')
    
    car_image_preview.short_description = 'Image'
    
    def get_queryset(self, request):
        """Optimize queryset for admin list view"""
        return super().get_queryset(request).select_related()


@admin.register(CarCategory)
class CarCategoryAdmin(admin.ModelAdmin):
    """Car Category admin interface"""
    
    list_display = ('name', 'icon', 'description_preview')
    search_fields = ('name', 'description')
    ordering = ('name',)
    
    def description_preview(self, obj):
        """Show truncated description"""
        if obj.description:
            return obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
        return '-'
    
    description_preview.short_description = 'Description'


@admin.register(CarFeature)
class CarFeatureAdmin(admin.ModelAdmin):
    """Car Feature admin interface"""
    
    list_display = ('name', 'icon', 'description_preview')
    search_fields = ('name', 'description')
    ordering = ('name',)
    
    def description_preview(self, obj):
        """Show truncated description"""
        if obj.description:
            return obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
        return '-'
    
    description_preview.short_description = 'Description'


@admin.register(CustomerCar)
class CustomerCarAdmin(admin.ModelAdmin):
    """Customer Provided Car admin interface"""
    
    list_display = ('full_name', 'owner', 'license_plate', 'approval_status', 'is_available', 'daily_rate', 'created_at')
    list_filter = ('approval_status', 'is_available', 'make', 'year', 'created_at')
    search_fields = ('make', 'model', 'license_plate', 'vin_number', 'owner__username')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Owner Information', {
            'fields': ('owner', 'approval_status', 'approved_by', 'admin_notes')
        }),
        ('Car Details', {
            'fields': ('make', 'model', 'year', 'color', 'license_plate', 'vin_number')
        }),
        ('Technical Specs', {
            'fields': ('engine_capacity', 'fuel_type', 'transmission', 'seating_capacity', 'mileage')
        }),
        ('Rental Rates', {
            'fields': ('daily_rate', 'weekly_rate', 'monthly_rate')
        }),
        ('Images', {
            'fields': ('main_image', 'image_2', 'image_3', 'image_4')
        }),
        ('Description', {
            'fields': ('description', 'features')
        }),
        ('Availability', {
            'fields': ('is_available',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')


@admin.register(CarRental)
class CarRentalAdmin(admin.ModelAdmin):
    """Car Rental admin interface"""
    
    list_display = ('customer', 'car_display', 'start_date', 'end_date', 'days', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'start_date', 'end_date', 'created_at')
    search_fields = ('customer__username', 'car__make', 'car__model', 'customer_car__make', 'customer_car__model')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Rental Information', {
            'fields': ('customer', 'car', 'customer_car', 'status')
        }),
        ('Rental Period', {
            'fields': ('start_date', 'end_date', 'days')
        }),
        ('Pricing', {
            'fields': ('daily_rate', 'total_amount')
        }),
        ('Locations', {
            'fields': ('pickup_location', 'dropoff_location')
        }),
        ('Additional Information', {
            'fields': ('notes',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def car_display(self, obj):
        """Display car information"""
        if obj.car:
            return f"{obj.car.full_name} (Platform)"
        elif obj.customer_car:
            return f"{obj.customer_car.full_name} (Owner: {obj.customer_car.owner.username})"
        return "N/A"
    
    car_display.short_description = 'Car'
