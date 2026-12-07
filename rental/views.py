from django.shortcuts import render,redirect, get_object_or_404

# Create your views here.

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
# pyrefly: ignore [missing-import]
from .models import Equipment,Booking,Payment,ContactMessage


def home(request):

    equipments = Equipment.objects.all()[:4]

    return render(
        request,
        'home.html',
        {
            'equipments': equipments
        }
    )

def about(request):
    return render(request, 'about.html')


def contact(request):

    success = False

    if request.method == 'POST':

        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        ContactMessage.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message
        )

        success = True

    return render(
        request,
        'contact.html',
        {
            'success': success
        }
    )


def equipments(request):

    equipments = Equipment.objects.all()

    categories = Equipment.objects.values_list(
        'category',
        flat=True
    ).distinct()

    selected_category = request.GET.get('category')
    search_query = request.GET.get('q')
    sort_option = request.GET.get('sort')

    if selected_category:

        equipments = equipments.filter(
            category=selected_category
        )

    if search_query:

        equipments = equipments.filter(
            name__icontains=search_query
        )

    if sort_option == 'price_low':

        equipments = equipments.order_by('price_per_day')

    elif sort_option == 'price_high':

        equipments = equipments.order_by('-price_per_day')

    return render(
        request,
        'equipments.html',
        {
            'equipments': equipments,
            'categories': categories,
            'selected_category': selected_category,
            'search_query': search_query,
            'sort_option': sort_option
        }
    )



def customer_login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            if user.is_staff:
                return redirect('admin_dashboard')

            next_url = request.GET.get('next')

            if next_url:
                return redirect(next_url)

            return redirect('home')


        else:

            return render(
                request,
                'login.html',
                {
                    'error': 'Invalid username or password.'
                }
            )

    return render(request, 'login.html')

def customer_register(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get(
            'confirm_password'
        )

        if len(password) < 8:

            return render(
                request,
                'register.html',
                {
                    'error': 'Password must be at least 8 characters long.'
                }
            )

        if not any(char.isdigit() for char in password):

            return render(
                request,
                'register.html',
                {
                    'error': 'Password must contain at least one number.'
                }
            )

        if not any(char.isupper() for char in password):

            return render(
                request,
                'register.html',
                {
                    'error': 'Password must contain at least one uppercase letter.'
                }
            )


        if password != confirm_password:

            return render(
                request,
                'register.html',
                {
                    'error': 'Passwords do not match.'
                }
            )

        if User.objects.filter(
            username=username
        ).exists():

            return render(
                request,
                'register.html',
                {
                    'error': 'Username already exists.'
                }
            )

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        login(request, user)

        return redirect('home')

    return render(request, 'register.html')


def customer_logout(request):

    logout(request)

    return redirect('home')

@login_required(login_url='customer_login')
def create_booking(request, id):

    from datetime import datetime

    equipment = get_object_or_404(
        Equipment,
        id=id
    )

    if request.method == 'POST':

        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')

        start = datetime.strptime(
            start_date,
            '%Y-%m-%d'
        ).date()

        end = datetime.strptime(
            end_date,
            '%Y-%m-%d'
        ).date()


        today = datetime.today().date()

        if start < today:

            return render(
                request,
                'booking.html',
                {
                    'equipment': equipment,
                    'start_date': start_date,
                    'end_date': end_date,
                    'error': 'Start date cannot be in the past.'
                }
            )

        if end <= start:

            return render(
                request,
                'booking.html',
                {
                    'equipment': equipment,
                    'start_date': start_date,
                    'end_date': end_date,
                    'error': 'End date must be after the start date.'
                }
            )

        overlapping = Booking.objects.filter(
            equipment=equipment,
            start_date__lt=end,
            end_date__gt=start
        )

        if overlapping.exists():

            return render(
                request,
                'booking.html',
                {
                    'equipment': equipment,
                    'start_date': start_date,
                    'end_date': end_date,
                    'error': 'This equipment is already booked for some of the selected dates. Please choose different dates.'
                }
            )

        total_days = (end - start).days

        total_amount = (
            total_days *
            equipment.price_per_day
        )

        booking = Booking.objects.create(

            customer=request.user,

            equipment=equipment,

            start_date=start,

            end_date=end,

            total_days=total_days,

            total_amount=total_amount,

            status='Pending'
        )

        return redirect('payment', booking.id)

    return render(
        request,
        'booking.html',
        {
            'equipment': equipment,
            'today': datetime.today().date()
        }
    )

@login_required(login_url='customer_login')
def my_bookings(request):

    bookings = Booking.objects.filter(
        customer=request.user
    ).order_by('-created_at')

    return render(
        request,
        'my_bookings.html',
        {
            'bookings': bookings
        }
    )

@login_required(login_url='customer_login')
def cancel_booking(request, id):

    booking = get_object_or_404(
        Booking,
        id=id,
        customer=request.user
    )

    if booking.status == 'Pending':

        booking.status = 'Cancelled'
        booking.save()

    return redirect('my_bookings')

@login_required(login_url='customer_login')
def payment(request, id):

    booking = get_object_or_404(
        Booking,
        id=id,
        customer=request.user
    )

    if request.method == 'POST':

        payment_method = request.POST.get(
            'payment_method'
        )

        Payment.objects.create(
            booking=booking,
            amount=booking.total_amount,
            payment_method=payment_method,
            status='Paid'
        )

        return render(
            request,
            'payment.html',
            {
                'booking': booking,
                'payment_success': True,
                'payment_method': payment_method
            }
        )

    return render(
        request,
        'payment.html',
        {
            'booking': booking
        }
    )

@login_required(login_url='admin_login')
def admin_dashboard(request):

    if not request.user.is_staff:
        return redirect('home')

    total_customers = User.objects.filter(
        is_staff=False
    ).count()

    total_equipment = Equipment.objects.count()

    total_bookings = Booking.objects.count()

    total_payments = Payment.objects.filter(
        status='Paid'
    ).count()

    bookings = Booking.objects.select_related(
        'customer',
        'equipment'
    ).order_by('-created_at')[:3]

    return render(
        request,
        'admin_dashboard.html',
        {
            'total_customers': total_customers,
            'total_equipment': total_equipment,
            'total_bookings': total_bookings,
            'total_payments': total_payments,
            'bookings': bookings,
        }
    )


@login_required(login_url='admin_login')
def admin_bookings(request):

    if not request.user.is_staff:
        return redirect('home')

    if request.method == 'POST':

        booking_id = request.POST.get('booking_id')
        new_status = request.POST.get('status')

        booking = get_object_or_404(
            Booking,
            id=booking_id
        )

        valid_statuses = [
            'Pending',
            'On Process',
            'Delivered'
        ]

        if new_status in valid_statuses:

            booking.status = new_status
            booking.save()

        return redirect('admin_bookings')

    bookings = Booking.objects.select_related(
        'customer',
        'equipment',
        'payment'
    ).order_by('-created_at')

    return render(
        request,
        'admin_bookings.html',
        {
            'bookings': bookings
        }
    )

@login_required(login_url='admin_login')
def admin_messages(request):

    if not request.user.is_staff:
        return redirect('home')

    messages_list = ContactMessage.objects.all().order_by('-created_at')

    return render(
        request,
        'admin_messages.html',
        {
            'messages_list': messages_list
        }
    )

def admin_login(request):

    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and user.is_staff:

            login(request, user)

            return redirect('admin_dashboard')

        else:

            return render(
                request,
                'admin_login.html',
                {
                    'error': 'Invalid admin username or password.'
                }
            )

    return render(
        request,
        'admin_login.html'
    )

@login_required(login_url='admin_login')
def admin_equipment(request):

    if not request.user.is_staff:
        return redirect('home')

    equipments = Equipment.objects.all().order_by('-created_at')

    return render(
        request,
        'admin_equipment.html',
        {
            'equipments': equipments
        }
    )

@login_required(login_url='admin_login')
def add_equipment(request):

    if not request.user.is_staff:
        return redirect('home')

    if request.method == 'POST':

        name = request.POST.get('name')
        category = request.POST.get('category')
        description = request.POST.get('description')
        price_per_day = request.POST.get('price_per_day')
        image = request.FILES.get('image')

        available = request.POST.get('available') == 'on'

        Equipment.objects.create(
            name=name,
            category=category,
            description=description,
            price_per_day=price_per_day,
            image=image,
            available=available
        )

        return redirect('admin_equipment')

    return render(
        request,
        'add_equipment.html'
    )

@login_required(login_url='admin_login')
def edit_equipment(request, id):

    if not request.user.is_staff:
        return redirect('home')

    equipment = get_object_or_404(
        Equipment,
        id=id
    )

    if request.method == 'POST':

        equipment.name = request.POST.get('name')
        equipment.category = request.POST.get('category')
        equipment.description = request.POST.get('description')
        equipment.price_per_day = request.POST.get(
            'price_per_day'
        )

        equipment.available = (
            request.POST.get('available') == 'on'
        )

        if request.FILES.get('image'):
            equipment.image = request.FILES.get('image')

        equipment.save()

        return redirect('admin_equipment')

    return render(
        request,
        'edit_equipment.html',
        {
            'equipment': equipment
        }
    )

@login_required(login_url='admin_login')
def delete_equipment(request, id):

    if not request.user.is_staff:
        return redirect('home')

    equipment = get_object_or_404(
        Equipment,
        id=id
    )

    if request.method == 'POST':

        equipment.delete()

        return redirect('admin_equipment')

    return render(
        request,
        'delete_equipment.html',
        {
            'equipment': equipment
        }
    )