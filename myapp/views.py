"""
Views — All public-facing and staff views for the Gaming Zone Booking System.
"""
import datetime
import stripe
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum, Count
from django.core.paginator import Paginator
from django.http import JsonResponse

from django.contrib.auth.models import User

stripe.api_key = settings.STRIPE_SECRET_KEY

from .models import (
    Category, Game, GameImage, Booking, Payment,
    Review, ContactUs, UserProfile, City
)
from .forms import (
    RegistrationForm, LoginForm, UserProfileForm,
    BookingForm, PaymentForm, ReviewForm, ContactForm
)
from .utils import generate_transaction_id, get_available_slots, calculate_total
from .decorators import admin_required


# ═══════════════════════════════════════════════
# PUBLIC PAGES
# ═══════════════════════════════════════════════

def home(request):
    """Home page — hero, featured games, categories, testimonials."""
    categories = Category.objects.annotate(game_count=Count('games'))[:6]
    featured_games = Game.objects.filter(is_available=True).select_related('category', 'city').prefetch_related('images', 'reviews')[:8]
    reviews = Review.objects.filter(is_approved=True).select_related('user', 'game')[:6]
    context = {
        'categories': categories,
        'featured_games': featured_games,
        'reviews': reviews,
        'total_games': Game.objects.count(),
        'total_users': UserProfile.objects.count(),
        'total_bookings': Booking.objects.filter(status='completed').count(),
    }
    return render(request, 'index.html', context)


def about(request):
    """About Us page."""
    return render(request, 'about.html')


def contact(request):
    """Contact Us page with form submission."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your message has been sent! We\'ll get back to you soon.')
            return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'contact.html', {'form': form})


# ═══════════════════════════════════════════════
# GAME BROWSING
# ═══════════════════════════════════════════════

def game_list(request):
    """Browse all games with filtering, search, and pagination."""
    games = Game.objects.filter(is_available=True).select_related('category', 'city').prefetch_related('images', 'reviews')

    # Search
    query = request.GET.get('q', '')
    if query:
        games = games.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )

    # Filter by category
    category_id = request.GET.get('category', '')
    if category_id:
        games = games.filter(category_id=category_id)

    # Filter by city
    city_id = request.GET.get('city', '')
    if city_id:
        games = games.filter(city_id=city_id)

    # Filter by price range
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    if min_price:
        games = games.filter(price_per_slot__gte=min_price)
    if max_price:
        games = games.filter(price_per_slot__lte=max_price)

    # Pagination
    paginator = Paginator(games, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.all()
    cities = City.objects.all()

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'cities': cities,
        'query': query,
        'selected_category': category_id,
        'selected_city': city_id,
        'min_price': min_price,
        'max_price': max_price,
    }
    return render(request, 'games/game_list.html', context)


def game_detail(request, game_id):
    """Game detail page — gallery, info, reviews, book now."""
    game = get_object_or_404(Game, id=game_id)
    images = game.images.all()
    reviews = game.reviews.filter(is_approved=True).select_related('user')

    # Check if user can review (has a completed booking and hasn't reviewed yet)
    can_review = False
    if request.user.is_authenticated:
        has_completed = Booking.objects.filter(
            user=request.user, game=game, status='completed'
        ).exists()
        has_reviewed = Review.objects.filter(user=request.user, game=game).exists()
        can_review = has_completed and not has_reviewed

    context = {
        'game': game,
        'images': images,
        'reviews': reviews,
        'can_review': can_review,
        'review_form': ReviewForm() if can_review else None,
    }
    return render(request, 'games/game_detail.html', context)


# ═══════════════════════════════════════════════
# BOOKING FLOW
# ═══════════════════════════════════════════════

@login_required
def create_booking(request, game_id):
    """Booking page — date/time slot picker, seat selector."""
    game = get_object_or_404(Game, id=game_id, is_available=True)

    if request.method == 'POST':
        booking_date_str = request.POST.get('booking_date')
        slot_time_str = request.POST.get('slot_time')
        seats_count = int(request.POST.get('seats_count', 1))

        try:
            booking_date = datetime.date.fromisoformat(booking_date_str)
            slot_time = datetime.time.fromisoformat(slot_time_str)
        except (ValueError, TypeError):
            messages.error(request, 'Invalid date or time format.')
            return redirect('create_booking', game_id=game_id)

        # Validate date is in the future
        if booking_date < datetime.date.today():
            messages.error(request, 'Cannot book a past date.')
            return redirect('create_booking', game_id=game_id)

        # Validate seats
        if seats_count < 1 or seats_count > game.max_seats:
            messages.error(request, f'Seats must be between 1 and {game.max_seats}.')
            return redirect('create_booking', game_id=game_id)

        # Check slot availability (prevent double booking)
        if Booking.objects.filter(
            game=game,
            booking_date=booking_date,
            slot_time=slot_time,
            status__in=['pending', 'confirmed']
        ).exists():
            messages.error(request, 'This slot is already booked. Please choose another.')
            return redirect('create_booking', game_id=game_id)

        total = calculate_total(game, seats_count)

        # Create booking
        booking = Booking.objects.create(
            user=request.user,
            game=game,
            booking_date=booking_date,
            slot_time=slot_time,
            seats_count=seats_count,
            total_amount=total,
            status='pending'
        )
        messages.success(request, 'Booking created! Please complete payment.')
        return redirect('process_payment', booking_id=booking.id)

    # GET — show booking form
    today = datetime.date.today().isoformat()
    context = {
        'game': game,
        'today': today,
        'max_seats': game.max_seats,
    }
    return render(request, 'booking/create_booking.html', context)


@login_required
def get_slots_api(request, game_id):
    """AJAX endpoint — return available slots for a given date."""
    game = get_object_or_404(Game, id=game_id)
    date_str = request.GET.get('date')
    if not date_str:
        return JsonResponse({'slots': []})

    try:
        date = datetime.date.fromisoformat(date_str)
    except ValueError:
        return JsonResponse({'slots': []})

    available = get_available_slots(game, date)
    slots = [s.strftime('%H:%M') for s in available]
    return JsonResponse({'slots': slots})


@login_required
def process_payment(request, booking_id):
    """Payment page — Stripe payment processing."""
    booking = get_object_or_404(Booking, pk=booking_id)

    # Permission check
    if booking.user != request.user and not request.user.is_staff:
        messages.error(request, "You are not authorized to process payment for this booking.")
        return redirect('home')

    # Check if payment already exists or booking is already confirmed
    if booking.status == 'confirmed' or hasattr(booking, 'payment'):
        messages.info(request, 'Payment already completed for this booking.')
        return redirect('booking_confirmation', booking_id=booking.id)

    if request.method == 'POST':
        payment_method_id = request.POST.get('stripe_payment_method_id')
        payment_method_type = request.POST.get('payment_method', 'card')

        if payment_method_id:
            # Real Stripe payment
            try:
                intent = stripe.PaymentIntent.create(
                    amount=int(booking.total_amount * 100),  # paise
                    currency='inr',
                    payment_method=payment_method_id,
                    confirm=True,
                    automatic_payment_methods={'enabled': True, 'allow_redirects': 'never'},
                    metadata={'booking_id': str(booking.id)},
                )
                txn_id = intent.id
                Payment.objects.create(
                    booking=booking,
                    amount=booking.total_amount,
                    payment_method='card',
                    transaction_id=txn_id,
                    status='success'
                )
                booking.status = 'confirmed'
                booking.save()
                messages.success(request, f'Payment successful! Transaction ID: {txn_id}')
                return redirect('booking_confirmation', booking_id=booking.id)
            except stripe.StripeError as e:
                messages.error(request, f'Payment failed: {e.user_message}')
        else:
            # Non-card methods (UPI / Wallet) — mock success
            form = PaymentForm(request.POST)
            if form.is_valid():
                txn_id = generate_transaction_id()
                Payment.objects.create(
                    booking=booking,
                    amount=booking.total_amount,
                    payment_method=form.cleaned_data['payment_method'],
                    transaction_id=txn_id,
                    status='success'
                )
                booking.status = 'confirmed'
                booking.save()
                messages.success(request, f'Payment successful! Transaction ID: {txn_id}')
                return redirect('booking_confirmation', booking_id=booking.id)

    form = PaymentForm()
    context = {
        'booking': booking,
        'form': form,
        'stripe_public_key': settings.STRIPE_PUBLIC_KEY,
    }
    return render(request, 'booking/payment.html', context)


@login_required
def booking_confirmation(request, booking_id):
    """Booking confirmation — ticket-style card."""
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)
    payment = getattr(booking, 'payment', None)
    context = {
        'booking': booking,
        'payment': payment,
    }
    return render(request, 'booking/confirmation.html', context)


@login_required
def cancel_booking(request, booking_id):
    """Cancel a pending/confirmed booking."""
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)

    if booking.status in ['pending', 'confirmed']:
        booking.status = 'cancelled'
        booking.save()

        # Refund if payment exists
        if hasattr(booking, 'payment') and booking.payment.status == 'success':
            booking.payment.status = 'refunded'
            booking.payment.save()
            messages.success(request, 'Booking cancelled and refund initiated.')
        else:
            messages.success(request, 'Booking cancelled successfully.')
    else:
        messages.error(request, 'This booking cannot be cancelled.')

    return redirect('user_dashboard')


# ═══════════════════════════════════════════════
# REVIEWS
# ═══════════════════════════════════════════════

@login_required
def add_review(request, game_id):
    """Submit a review for a game (completed bookings only)."""
    game = get_object_or_404(Game, id=game_id)

    # Verify user has a completed booking
    has_completed = Booking.objects.filter(
        user=request.user, game=game, status='completed'
    ).exists()
    has_reviewed = Review.objects.filter(user=request.user, game=game).exists()

    if not has_completed:
        messages.error(request, 'You can only review games you\'ve completed.')
        return redirect('game_detail', game_id=game_id)

    if has_reviewed:
        messages.info(request, 'You have already reviewed this game.')
        return redirect('game_detail', game_id=game_id)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.game = game
            review.save()
            messages.success(request, 'Your review has been submitted and will appear after approval.')
            return redirect('game_detail', game_id=game_id)
    else:
        form = ReviewForm()

    return render(request, 'games/game_detail.html', {
        'game': game,
        'images': game.images.all(),
        'reviews': game.reviews.filter(is_approved=True),
        'can_review': True,
        'review_form': form,
    })


# ═══════════════════════════════════════════════
# AUTH
# ═══════════════════════════════════════════════

def register_view(request):
    """User registration."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}! Your account has been created.')
            return redirect('home')
    else:
        form = RegistrationForm()

    return render(request, 'auth/register.html', {'form': form})


def login_view(request):
    """User login."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()

    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    """User logout."""
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')





# ═══════════════════════════════════════════════
# USER DASHBOARD
# ═══════════════════════════════════════════════

@login_required
def user_dashboard(request):
    """User dashboard — profile, booking history, reviews."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    bookings = Booking.objects.filter(user=request.user).select_related('game', 'payment')
    reviews = Review.objects.filter(user=request.user).select_related('game')

    context = {
        'profile': profile,
        'bookings': bookings,
        'reviews': reviews,
    }
    return render(request, 'user/dashboard.html', context)


@login_required
def edit_profile(request):
    """Edit user profile."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            # Update User model fields
            request.user.first_name = form.cleaned_data['first_name']
            request.user.last_name = form.cleaned_data['last_name']
            request.user.email = form.cleaned_data['email']
            request.user.save()
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('user_dashboard')
    else:
        form = UserProfileForm(instance=profile, initial={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
        })

    return render(request, 'user/edit_profile.html', {'form': form})


# ═══════════════════════════════════════════════
# STAFF DASHBOARD (optional bonus)
# ═══════════════════════════════════════════════

@admin_required
def staff_dashboard(request):
    """Staff dashboard with stats and charts."""
    total_bookings = Booking.objects.count()
    total_revenue = Payment.objects.filter(status='success').aggregate(
        total=Sum('amount')
    )['total'] or 0
    total_users = UserProfile.objects.count()
    total_games = Game.objects.count()
    recent_bookings = Booking.objects.select_related('user', 'game').order_by('-created_at')[:10]
    pending_reviews = Review.objects.filter(is_approved=False).count()
    unread_contacts = ContactUs.objects.filter(is_replied=False).count()

    # Monthly booking stats for chart (last 6 months)
    monthly_stats = []
    today = datetime.date.today()
    for i in range(5, -1, -1):
        month_start = (today.replace(day=1) - datetime.timedelta(days=30 * i)).replace(day=1)
        if i > 0:
            month_end = (today.replace(day=1) - datetime.timedelta(days=30 * (i - 1))).replace(day=1)
        else:
            month_end = today + datetime.timedelta(days=1)
        count = Booking.objects.filter(
            created_at__gte=month_start,
            created_at__lt=month_end
        ).count()
        monthly_stats.append({
            'month': month_start.strftime('%b %Y'),
            'count': count
        })

    context = {
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
        'total_users': total_users,
        'total_games': total_games,
        'recent_bookings': recent_bookings,
        'pending_reviews': pending_reviews,
        'unread_contacts': unread_contacts,
        'monthly_stats': monthly_stats,
    }
    return render(request, 'dashboard/staff_dashboard.html', context)


# ═══════════════════════════════════════════════
# ERROR HANDLERS
# ═══════════════════════════════════════════════

def custom_404(request, exception):
    """Custom 404 page."""
    return render(request, '404.html', status=404)


def custom_500(request):
    """Custom 500 page."""
    return render(request, '500.html', status=500)
