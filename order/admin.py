from django.contrib import admin
from .models import RentalOrder


@admin.register(RentalOrder)
class RentalOrderAdmin(admin.ModelAdmin):
    """Rental Order admin interface"""
    
    list_display = ('order_number', 'customer', 'car_display', 'start_date', 'end_date', 'total_amount', 'status', 'payment_status', 'created_at')
    list_filter = ('status', 'payment_status', 'start_date', 'created_at')
    search_fields = ('order_number', 'customer__username', 'car__make', 'car__model', 'customer_car__make', 'customer_car__model')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'customer', 'car', 'customer_car', 'status')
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
        ('Provider Response', {
            'fields': ('provider_notes',)
        }),
        ('Payment Details', {
            'fields': ('payment_status', 'payment_method', 'payment_date', 'transaction_id')
        }),
        ('Additional Information', {
            'fields': ('customer_notes',)
        }),
    )
    
    readonly_fields = ('order_number', 'created_at', 'updated_at', 'payment_date')
    
    def car_display(self, obj):
        """Display car information"""
        if obj.car:
            return f"{obj.car.full_name} (Platform)"
        elif obj.customer_car:
            return f"{obj.customer_car.full_name} (Owner: {obj.customer_car.owner.username})"
        return "N/A"
    
    car_display.short_description = 'Car'
