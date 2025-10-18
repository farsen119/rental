from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Car, CarCategory, CarFeature, CustomerCar, CarRental
from order.models import RentalOrder


def is_staff_or_superuser(user):
    """Check if user is staff or superuser"""
    return user.is_staff or user.is_superuser


def car_list_view(request):
    """Display all available cars (both platform and customer cars)"""
    # Get platform cars
    platform_cars = Car.objects.filter(is_active=True, status='available').order_by('-created_at')
    
    # Get approved customer cars
    customer_cars = CustomerCar.objects.filter(approval_status='approved', is_available=True).order_by('-created_at')
    
    # Combine both querysets - convert to list for filtering
    all_cars = []
    
    # Add platform cars
    for car in platform_cars:
        all_cars.append({
            'id': car.id,
            'type': 'platform',
            'obj': car,
            'make': car.make,
            'model': car.model,
            'year': car.year,
            'color': car.color,
            'fuel_type': car.fuel_type,
            'transmission': car.transmission,
            'description': car.description,
            'main_image': car.main_image,
            'seating_capacity': car.seating_capacity,
            'engine_capacity': car.engine_capacity,
            'mileage': car.mileage,
            'daily_rate': car.daily_rate,
            'weekly_rate': car.weekly_rate,
            'is_featured': car.is_featured,
            'full_name': car.full_name,
        })
    
    # Add customer cars
    for car in customer_cars:
        all_cars.append({
            'id': car.id,
            'type': 'customer',
            'obj': car,
            'make': car.make,
            'model': car.model,
            'year': car.year,
            'color': car.color,
            'fuel_type': car.fuel_type,
            'transmission': car.transmission,
            'description': car.description,
            'main_image': car.main_image,
            'seating_capacity': car.seating_capacity,
            'engine_capacity': car.engine_capacity,
            'mileage': car.mileage,
            'daily_rate': car.daily_rate,
            'weekly_rate': car.weekly_rate,
            'is_featured': False,
            'full_name': car.full_name,
            'owner': car.owner,
        })
    
    # Search functionality
    search_query = request.GET.get('search')
    if search_query:
        all_cars = [car for car in all_cars if 
                    search_query.lower() in car['make'].lower() or
                    search_query.lower() in car['model'].lower() or
                    search_query.lower() in car['color'].lower() or
                    search_query.lower() in car['description'].lower()]
    
    # Filter by make
    make_filter = request.GET.get('make')
    if make_filter:
        all_cars = [car for car in all_cars if car['make'].lower() == make_filter.lower()]
    
    # Filter by fuel type
    fuel_filter = request.GET.get('fuel_type')
    if fuel_filter:
        all_cars = [car for car in all_cars if car['fuel_type'] == fuel_filter]
    
    # Filter by transmission
    transmission_filter = request.GET.get('transmission')
    if transmission_filter:
        all_cars = [car for car in all_cars if car['transmission'] == transmission_filter]
    
    # Get unique makes for filter dropdown
    makes = list(set([car['make'] for car in all_cars]))
    makes.sort()
    
    # Pagination
    paginator = Paginator(all_cars, 12)  # Show 12 cars per page
    page_number = request.GET.get('page')
    cars = paginator.get_page(page_number)
    
    context = {
        'cars': cars,
        'makes': makes,
        'search_query': search_query,
        'make_filter': make_filter,
        'fuel_filter': fuel_filter,
        'transmission_filter': transmission_filter,
    }
    
    return render(request, 'product/car_list.html', context)


def car_detail_view(request, car_id):
    """Display detailed view of a single car"""
    car = get_object_or_404(Car, id=car_id, is_active=True)
    
    # Get related cars (same make)
    related_cars = Car.objects.filter(
        make=car.make,
        is_active=True,
        status='available'
    ).exclude(id=car.id)[:4]
    
    context = {
        'car': car,
        'related_cars': related_cars,
    }
    
    return render(request, 'product/car_detail.html', context)


def featured_cars_view(request):
    """Display featured cars"""
    featured_cars = Car.objects.filter(
        is_featured=True,
        is_active=True,
        status='available'
    ).order_by('-created_at')
    
    context = {
        'featured_cars': featured_cars,
    }
    
    return render(request, 'product/featured_cars.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def add_car_view(request):
    """Add new car from frontend"""
    if request.method == 'POST':
        # Get form data
        make = request.POST.get('make')
        model = request.POST.get('model')
        year = request.POST.get('year')
        color = request.POST.get('color')
        license_plate = request.POST.get('license_plate')
        vin_number = request.POST.get('vin_number')
        engine_capacity = request.POST.get('engine_capacity')
        fuel_type = request.POST.get('fuel_type')
        transmission = request.POST.get('transmission')
        seating_capacity = request.POST.get('seating_capacity')
        mileage = request.POST.get('mileage')
        daily_rate = request.POST.get('daily_rate')
        weekly_rate = request.POST.get('weekly_rate')
        monthly_rate = request.POST.get('monthly_rate')
        status = request.POST.get('status', 'available')
        is_featured = request.POST.get('is_featured') == 'on'
        is_active = request.POST.get('is_active', 'on') == 'on'
        description = request.POST.get('description')
        features = request.POST.get('features', '')
        insurance_coverage = request.POST.get('insurance_coverage', '')
        main_image = request.FILES.get('main_image')
        image_2 = request.FILES.get('image_2')
        image_3 = request.FILES.get('image_3')
        image_4 = request.FILES.get('image_4')
        
        # Validation
        errors = {}
        
        if not make:
            errors['make'] = 'Make is required'
        if not model:
            errors['model'] = 'Model is required'
        if not year:
            errors['year'] = 'Year is required'
        if not license_plate:
            errors['license_plate'] = 'License plate is required'
        elif Car.objects.filter(license_plate=license_plate).exists():
            errors['license_plate'] = 'License plate already exists'
        if not vin_number:
            errors['vin_number'] = 'VIN number is required'
        elif Car.objects.filter(vin_number=vin_number).exists():
            errors['vin_number'] = 'VIN number already exists'
        if not main_image:
            errors['main_image'] = 'Main image is required'
        
        if errors:
            context = {
                'errors': errors,
                'form_data': request.POST
            }
            return render(request, 'product/add_car.html', context)
        
        # Create car
        try:
            car = Car.objects.create(
                make=make,
                model=model,
                year=int(year),
                color=color,
                license_plate=license_plate,
                vin_number=vin_number,
                engine_capacity=float(engine_capacity),
                fuel_type=fuel_type,
                transmission=transmission,
                seating_capacity=int(seating_capacity),
                mileage=int(mileage),
                daily_rate=float(daily_rate),
                weekly_rate=float(weekly_rate),
                monthly_rate=float(monthly_rate),
                status=status,
                is_featured=is_featured,
                is_active=is_active,
                description=description,
                features=features,
                insurance_coverage=insurance_coverage,
                main_image=main_image
            )
            
            # Add additional images if provided
            if image_2:
                car.image_2 = image_2
            if image_3:
                car.image_3 = image_3
            if image_4:
                car.image_4 = image_4
            car.save()
            
            messages.success(request, f'Car {car.full_name} added successfully!')
            return redirect('product:car_detail', car_id=car.id)
            
        except Exception as e:
            messages.error(request, f'Error adding car: {str(e)}')
            context = {
                'errors': {'general': str(e)},
                'form_data': request.POST
            }
            return render(request, 'product/add_car.html', context)
    
    return render(request, 'product/add_car.html')


@login_required
@user_passes_test(is_staff_or_superuser)
def edit_car_view(request, car_id):
    """Edit car from frontend (Admin only)"""
    car = get_object_or_404(Car, id=car_id)
    
    if request.method == 'POST':
        # Get form data
        make = request.POST.get('make')
        model = request.POST.get('model')
        year = request.POST.get('year')
        color = request.POST.get('color')
        license_plate = request.POST.get('license_plate')
        vin_number = request.POST.get('vin_number')
        engine_capacity = request.POST.get('engine_capacity')
        fuel_type = request.POST.get('fuel_type')
        transmission = request.POST.get('transmission')
        seating_capacity = request.POST.get('seating_capacity')
        mileage = request.POST.get('mileage')
        daily_rate = request.POST.get('daily_rate')
        weekly_rate = request.POST.get('weekly_rate')
        monthly_rate = request.POST.get('monthly_rate')
        status = request.POST.get('status', 'available')
        is_featured = request.POST.get('is_featured') == 'on'
        is_active = request.POST.get('is_active', 'on') == 'on'
        description = request.POST.get('description')
        features = request.POST.get('features', '')
        insurance_coverage = request.POST.get('insurance_coverage', '')
        main_image = request.FILES.get('main_image')
        image_2 = request.FILES.get('image_2')
        image_3 = request.FILES.get('image_3')
        image_4 = request.FILES.get('image_4')
        
        # Validation
        errors = {}
        
        if not make:
            errors['make'] = 'Make is required'
        if not model:
            errors['model'] = 'Model is required'
        if not year:
            errors['year'] = 'Year is required'
        if not license_plate:
            errors['license_plate'] = 'License plate is required'
        elif Car.objects.filter(license_plate=license_plate).exclude(id=car_id).exists():
            errors['license_plate'] = 'License plate already exists'
        if not vin_number:
            errors['vin_number'] = 'VIN number is required'
        elif Car.objects.filter(vin_number=vin_number).exclude(id=car_id).exists():
            errors['vin_number'] = 'VIN number already exists'
        
        if errors:
            context = {
                'car': car,
                'errors': errors,
                'form_data': request.POST
            }
            return render(request, 'product/edit_car.html', context)
        
        # Update car
        try:
            car.make = make
            car.model = model
            car.year = int(year)
            car.color = color
            car.license_plate = license_plate
            car.vin_number = vin_number
            car.engine_capacity = float(engine_capacity)
            car.fuel_type = fuel_type
            car.transmission = transmission
            car.seating_capacity = int(seating_capacity)
            car.mileage = int(mileage)
            car.daily_rate = float(daily_rate)
            car.weekly_rate = float(weekly_rate)
            car.monthly_rate = float(monthly_rate)
            car.status = status
            car.is_featured = is_featured
            car.is_active = is_active
            car.description = description
            car.features = features
            car.insurance_coverage = insurance_coverage
            
            # Update images if provided
            if main_image:
                car.main_image = main_image
            if image_2:
                car.image_2 = image_2
            if image_3:
                car.image_3 = image_3
            if image_4:
                car.image_4 = image_4
            
            car.save()
            
            messages.success(request, f'Car {car.full_name} updated successfully!')
            return redirect('product:car_detail', car_id=car.id)
            
        except Exception as e:
            messages.error(request, f'Error updating car: {str(e)}')
            context = {
                'car': car,
                'errors': {'general': str(e)},
                'form_data': request.POST
            }
            return render(request, 'product/edit_car.html', context)
    
    context = {
        'car': car
    }
    return render(request, 'product/edit_car.html', context)


@login_required
def provide_car_view(request):
    """Customer can provide their car for rental on the platform"""
    if request.method == 'POST':
        # Get form data
        make = request.POST.get('make')
        model = request.POST.get('model')
        year = request.POST.get('year')
        color = request.POST.get('color')
        license_plate = request.POST.get('license_plate')
        vin_number = request.POST.get('vin_number')
        engine_capacity = request.POST.get('engine_capacity')
        fuel_type = request.POST.get('fuel_type')
        transmission = request.POST.get('transmission')
        seating_capacity = request.POST.get('seating_capacity')
        mileage = request.POST.get('mileage')
        daily_rate = request.POST.get('daily_rate')
        weekly_rate = request.POST.get('weekly_rate')
        monthly_rate = request.POST.get('monthly_rate')
        description = request.POST.get('description')
        features = request.POST.get('features', '')
        main_image = request.FILES.get('main_image')
        image_2 = request.FILES.get('image_2')
        image_3 = request.FILES.get('image_3')
        image_4 = request.FILES.get('image_4')
        
        # Validation
        errors = {}
        
        if not make:
            errors['make'] = 'Make is required'
        if not model:
            errors['model'] = 'Model is required'
        if not year:
            errors['year'] = 'Year is required'
        if not license_plate:
            errors['license_plate'] = 'License plate is required'
        elif CustomerCar.objects.filter(license_plate=license_plate).exists():
            errors['license_plate'] = 'License plate already exists'
        if not vin_number:
            errors['vin_number'] = 'VIN number is required'
        elif CustomerCar.objects.filter(vin_number=vin_number).exists():
            errors['vin_number'] = 'VIN number already exists'
        if not main_image:
            errors['main_image'] = 'Main image is required'
        if not description:
            errors['description'] = 'Description is required'
        
        if errors:
            context = {
                'errors': errors,
                'form_data': request.POST
            }
            return render(request, 'product/provide_car.html', context)
        
        # Create customer car
        try:
            customer_car = CustomerCar.objects.create(
                owner=request.user,
                make=make,
                model=model,
                year=int(year),
                color=color,
                license_plate=license_plate,
                vin_number=vin_number,
                engine_capacity=float(engine_capacity),
                fuel_type=fuel_type,
                transmission=transmission,
                seating_capacity=int(seating_capacity),
                mileage=int(mileage),
                daily_rate=float(daily_rate),
                weekly_rate=float(weekly_rate),
                monthly_rate=float(monthly_rate),
                description=description,
                features=features,
                main_image=main_image,
                approval_status='pending'
            )
            
            # Add additional images if provided
            if image_2:
                customer_car.image_2 = image_2
            if image_3:
                customer_car.image_3 = image_3
            if image_4:
                customer_car.image_4 = image_4
            customer_car.save()
            
            messages.success(request, f'Your car {customer_car.full_name} has been submitted for approval!')
            return redirect('product:my_cars')
            
        except Exception as e:
            messages.error(request, f'Error adding car: {str(e)}')
            context = {
                'errors': {'general': str(e)},
                'form_data': request.POST
            }
            return render(request, 'product/provide_car.html', context)
    
    return render(request, 'product/provide_car.html')


@login_required
def my_cars_view(request):
    """View customer's own provided cars"""
    my_cars = CustomerCar.objects.filter(owner=request.user).order_by('-created_at')
    
    context = {
        'my_cars': my_cars
    }
    
    return render(request, 'product/my_cars.html', context)


@login_required
def rent_car_view(request, car_id, car_type='platform'):
    """Customer can rent a car"""
    if car_type == 'platform':
        car = get_object_or_404(Car, id=car_id, is_active=True, status='available')
        is_platform_car = True
    else:
        car = get_object_or_404(CustomerCar, id=car_id, approval_status='approved', is_available=True)
        is_platform_car = False
    
    if request.method == 'POST':
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        pickup_location = request.POST.get('pickup_location')
        dropoff_location = request.POST.get('dropoff_location')
        notes = request.POST.get('notes', '')
        
        # Validation
        errors = {}
        
        if not start_date:
            errors['start_date'] = 'Start date is required'
        if not end_date:
            errors['end_date'] = 'End date is required'
        if not pickup_location:
            errors['pickup_location'] = 'Pickup location is required'
        if not dropoff_location:
            errors['dropoff_location'] = 'Drop-off location is required'
        
        if errors:
            context = {
                'car': car,
                'errors': errors,
                'start_date': start_date,
                'end_date': end_date,
                'pickup_location': pickup_location,
                'dropoff_location': dropoff_location,
                'notes': notes
            }
            return render(request, 'product/rent_car.html', context)
        
        # Calculate days and total
        from datetime import datetime
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
        days = (end - start).days + 1
        total_amount = float(car.daily_rate) * days
        
        # Create rental order
        try:
            if is_platform_car:
                order = RentalOrder.objects.create(
                    customer=request.user,
                    car=car,
                    start_date=start,
                    end_date=end,
                    days=days,
                    daily_rate=car.daily_rate,
                    total_amount=total_amount,
                    pickup_location=pickup_location,
                    dropoff_location=dropoff_location,
                    customer_notes=notes,
                    status='confirmed'  # Platform cars auto-confirmed
                )
            else:
                order = RentalOrder.objects.create(
                    customer=request.user,
                    customer_car=car,
                    start_date=start,
                    end_date=end,
                    days=days,
                    daily_rate=car.daily_rate,
                    total_amount=total_amount,
                    pickup_location=pickup_location,
                    dropoff_location=dropoff_location,
                    customer_notes=notes,
                    status='pending'  # Customer cars need provider approval
                )
            
            messages.success(request, f'Your rental request for {car.full_name} has been submitted!')
            return redirect('order:my_orders')
            
        except Exception as e:
            messages.error(request, f'Error creating rental: {str(e)}')
            context = {
                'car': car,
                'errors': {'general': str(e)},
                'start_date': start_date,
                'end_date': end_date,
                'pickup_location': pickup_location,
                'dropoff_location': dropoff_location,
                'notes': notes
            }
            return render(request, 'product/rent_car.html', context)
    
    context = {
        'car': car,
        'is_platform_car': is_platform_car
    }
    
    return render(request, 'product/rent_car.html', context)


@login_required
def my_rentals_view(request):
    """View customer's rental history"""
    rentals = CarRental.objects.filter(customer=request.user).order_by('-created_at')
    
    context = {
        'rentals': rentals
    }
    
    return render(request, 'product/my_rentals.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def pending_cars_view(request):
    """Admin view to see pending customer car approvals"""
    pending_cars = CustomerCar.objects.filter(approval_status='pending').order_by('-created_at')
    
    context = {
        'pending_cars': pending_cars
    }
    
    return render(request, 'product/pending_cars.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def approve_car_view(request, car_id):
    """Approve a customer car"""
    customer_car = get_object_or_404(CustomerCar, id=car_id)
    customer_car.approval_status = 'approved'
    customer_car.approved_by = request.user
    customer_car.save()
    
    messages.success(request, f'Car {customer_car.full_name} has been approved!')
    return redirect('product:pending_cars')


@login_required
@user_passes_test(is_staff_or_superuser)
def reject_car_view(request, car_id):
    """Reject a customer car"""
    customer_car = get_object_or_404(CustomerCar, id=car_id)
    
    if request.method == 'POST':
        admin_notes = request.POST.get('admin_notes', '')
        customer_car.approval_status = 'rejected'
        customer_car.approved_by = request.user
        customer_car.admin_notes = admin_notes
        customer_car.save()
        
        messages.success(request, f'Car {customer_car.full_name} has been rejected.')
        return redirect('product:pending_cars')
    
    context = {
        'customer_car': customer_car
    }
    
    return render(request, 'product/reject_car.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def pending_rentals_view(request):
    """Admin view to see pending rental approvals"""
    pending_rentals = CarRental.objects.filter(status='pending').order_by('-created_at')
    
    context = {
        'pending_rentals': pending_rentals
    }
    
    return render(request, 'product/pending_rentals.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def approve_rental_view(request, rental_id):
    """Approve a rental request"""
    rental = get_object_or_404(CarRental, id=rental_id)
    rental.status = 'approved'
    rental.save()
    
    messages.success(request, f'Rental request for {rental.car_info.full_name} has been approved!')
    return redirect('product:pending_rentals')


@login_required
@user_passes_test(is_staff_or_superuser)
def reject_rental_view(request, rental_id):
    """Reject a rental request"""
    rental = get_object_or_404(CarRental, id=rental_id)
    rental.status = 'cancelled'
    rental.save()
    
    messages.success(request, f'Rental request for {rental.car_info.full_name} has been rejected.')
    return redirect('product:pending_rentals')


@login_required
def my_rental_requests_view(request):
    """Provider view - see rental requests for their cars"""
    # Get rental requests for cars owned by this user
    rental_requests = CarRental.objects.filter(
        customer_car__owner=request.user,
        status='pending'
    ).order_by('-created_at')
    
    context = {
        'rental_requests': rental_requests
    }
    
    return render(request, 'product/my_rental_requests.html', context)


@login_required
def provider_accept_rental(request, rental_id):
    """Provider accepts a rental request"""
    rental = get_object_or_404(CarRental, id=rental_id, customer_car__owner=request.user)
    rental.status = 'provider_accepted'
    rental.save()
    
    messages.success(request, f'You have accepted the rental request! Customer can now proceed with payment.')
    return redirect('product:my_rental_requests')


@login_required
def provider_reject_rental(request, rental_id):
    """Provider rejects a rental request"""
    rental = get_object_or_404(CarRental, id=rental_id, customer_car__owner=request.user)
    
    if request.method == 'POST':
        provider_notes = request.POST.get('provider_notes', '')
        rental.status = 'provider_rejected'
        rental.provider_notes = provider_notes
        rental.save()
        
        messages.success(request, 'Rental request has been rejected.')
        return redirect('product:my_rental_requests')
    
    context = {
        'rental': rental
    }
    
    return render(request, 'product/provider_reject_rental.html', context)


@login_required
def my_orders_view(request):
    """Customer view - see orders (accepted rentals ready for payment)"""
    orders = CarRental.objects.filter(
        customer=request.user,
        status__in=['provider_accepted', 'payment_pending', 'confirmed', 'active']
    ).order_by('-created_at')
    
    context = {
        'orders': orders
    }
    
    return render(request, 'product/my_orders.html', context)


@login_required
def process_payment_view(request, rental_id):
    """Process payment for an order"""
    rental = get_object_or_404(CarRental, id=rental_id, customer=request.user)
    
    if request.method == 'POST':
        # Dummy payment processing
        from django.utils import timezone
        rental.payment_status = True
        rental.payment_date = timezone.now()
        rental.status = 'confirmed'
        rental.save()
        
        messages.success(request, f'Payment successful! Your rental for {rental.car_info.full_name} is confirmed!')
        return redirect('product:my_orders')
    
    context = {
        'rental': rental
    }
    
    return render(request, 'product/payment.html', context)
