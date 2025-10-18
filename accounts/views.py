from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from .models import User


def home_view(request):
    """Home page view"""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    return render(request, 'accounts/home.html')


def register_view(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('accounts:profile')
    
    if request.method == 'POST':
        # Get form data
        username = request.POST.get('username')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        profile_pic = request.FILES.get('profile_pic')
        
        # Validation
        errors = {}
        
        if not username:
            errors['username'] = 'Username is required'
        elif User.objects.filter(username=username).exists():
            errors['username'] = 'Username already exists'
            
        if not email:
            errors['email'] = 'Email is required'
        elif User.objects.filter(email=email).exists():
            errors['email'] = 'Email already exists'
            
        if not first_name:
            errors['first_name'] = 'First name is required'
            
        if not last_name:
            errors['last_name'] = 'Last name is required'
            
        if not password1:
            errors['password1'] = 'Password is required'
        elif len(password1) < 8:
            errors['password1'] = 'Password must be at least 8 characters long'
            
        if not password2:
            errors['password2'] = 'Confirm password is required'
        elif password1 != password2:
            errors['password2'] = 'Passwords do not match'
        
        if errors:
            # Return form with errors
            context = {
                'username': username,
                'email': email,
                'first_name': first_name,
                'last_name': last_name,
                'phone': phone,
                'address': address,
                'errors': errors
            }
            return render(request, 'accounts/register.html', context)
        
        # Create user
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password1,
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                address=address,
                is_staff=False  # Regular users are not staff
            )
            
            if profile_pic:
                user.profile_pic = profile_pic
                user.save()
            
            messages.success(request, f'Account created successfully for {username}!')
            login(request, user)
            return redirect('accounts:profile')
            
        except Exception as e:
            # Log the error for debugging
            print(f"Registration error: {str(e)}")
            messages.error(request, f'Error creating account: {str(e)}')
            context = {
                'username': username,
                'email': email,
                'first_name': first_name,
                'last_name': last_name,
                'phone': phone,
                'address': address,
                'errors': {'general': f'An error occurred: {str(e)}'}
            }
            return render(request, 'accounts/register.html', context)
    
    return render(request, 'accounts/register.html')


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        # Redirect based on user type
        if request.user.is_superuser or request.user.is_staff:
            return redirect('accounts:dashboard')
        else:
            return redirect('accounts:profile')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if not username or not password:
            messages.error(request, 'Please enter both username and password.')
            return render(request, 'accounts/login.html', {
                'username': username
            })
        
        user = authenticate(username=username, password=password)
        if user is not None:
            if user.is_active:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                
                # Redirect based on user type
                if user.is_superuser or user.is_staff:
                    return redirect('accounts:dashboard')
                else:
                    return redirect('accounts:profile')
            else:
                messages.error(request, 'Your account is disabled.')
        else:
            messages.error(request, 'Invalid username or password.')
        
        return render(request, 'accounts/login.html', {
            'username': username
        })
    
    return render(request, 'accounts/login.html')


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('accounts:login')


@login_required
def profile_view(request):
    """User profile view"""
    return render(request, 'accounts/profile.html', {'user': request.user})


@login_required
def edit_profile_view(request):
    """Edit user profile view"""
    if request.method == 'POST':
        # Get form data
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        profile_pic = request.FILES.get('profile_pic')
        
        # Validation
        errors = {}
        
        if not first_name:
            errors['first_name'] = 'First name is required'
            
        if not last_name:
            errors['last_name'] = 'Last name is required'
            
        if not email:
            errors['email'] = 'Email is required'
        elif User.objects.filter(email=email).exclude(id=request.user.id).exists():
            errors['email'] = 'Email already exists'
        
        if errors:
            context = {
                'first_name': first_name,
                'last_name': last_name,
                'email': email,
                'phone': phone,
                'address': address,
                'errors': errors
            }
            return render(request, 'accounts/edit_profile.html', context)
        
        # Update user
        try:
            user = request.user
            user.first_name = first_name
            user.last_name = last_name
            user.email = email
            user.phone = phone
            user.address = address
            
            if profile_pic:
                user.profile_pic = profile_pic
            
            user.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('accounts:profile')
            
        except Exception as e:
            messages.error(request, f'Error updating profile: {str(e)}')
            context = {
                'first_name': first_name,
                'last_name': last_name,
                'email': email,
                'phone': phone,
                'address': address,
                'errors': {'general': 'An error occurred while updating your profile'}
            }
            return render(request, 'accounts/edit_profile.html', context)
    
    return render(request, 'accounts/edit_profile.html')


@login_required
def dashboard_view(request):
    """Dashboard view with role-based access"""
    user = request.user
    context = {
        'user': user,
        'is_admin': user.is_staff or user.is_superuser,
        'is_customer': not (user.is_staff or user.is_superuser),
        'is_superuser': user.is_superuser,
    }
    
    if user.is_staff or user.is_superuser:
        # Admin dashboard - show all users, statistics, etc.
        users = User.objects.all()
        context['total_users'] = users.count()
        context['total_customers'] = users.filter(is_staff=False, is_superuser=False).count()
        context['total_admins'] = users.filter(is_staff=True).count()
        context['recent_users'] = users.order_by('-date_joined')[:5]
        return render(request, 'accounts/admin_dashboard.html', context)
    else:
        # Customer dashboard - show user's rentals, profile, etc.
        return render(request, 'accounts/customer_dashboard.html', context)
