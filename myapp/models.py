"""
Gaming Zone Booking System — Database Models.

All 12 models with proper relationships, constraints,
and Django ORM best practices.
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


# ═══════════════════════════════════════════════
# LOCATION MODELS
# ═══════════════════════════════════════════════

class Country(models.Model):
    """Country for gaming zone locations."""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=5, unique=True, help_text="ISO country code (e.g., IN, US)")

    class Meta:
        verbose_name_plural = "Countries"
        ordering = ['name']

    def __str__(self):
        return self.name


class State(models.Model):
    """State/province within a country."""
    name = models.CharField(max_length=100)
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='states')

    class Meta:
        ordering = ['name']
        # unique_together enforced at the application level for MongoDB compatibility

    def __str__(self):
        return f"{self.name}, {self.country.name}"


class City(models.Model):
    """City within a state — represents a gaming zone branch location."""
    name = models.CharField(max_length=100)
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='cities')

    class Meta:
        verbose_name_plural = "Cities"
        ordering = ['name']
        # unique_together enforced at the application level for MongoDB compatibility

    def __str__(self):
        return f"{self.name}, {self.state.name}"


# ═══════════════════════════════════════════════
# GAME MODELS
# ═══════════════════════════════════════════════

class Category(models.Model):
    """Game categories (Racing, Shooting, VR, Arcade, etc.)."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(
        max_length=50, blank=True,
        help_text="Font Awesome class, e.g. 'fas fa-car'"
    )

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name


class Game(models.Model):
    """A bookable game at a gaming zone."""
    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='games')
    description = models.TextField()
    price_per_slot = models.DecimalField(max_digits=10, decimal_places=2)
    duration_minutes = models.PositiveIntegerField(default=60, help_text="Slot duration in minutes")
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='games')
    is_available = models.BooleanField(default=True)
    max_seats = models.PositiveIntegerField(default=4, help_text="Max seats/consoles per slot")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.city.name})"

    @property
    def primary_image(self):
        """Return the primary image or first available image (uses prefetched cache if available)."""
        if hasattr(self, '_prefetched_objects_cache') and 'images' in self._prefetched_objects_cache:
            imgs = self._prefetched_objects_cache['images']
            for img in imgs:
                if img.is_primary:
                    return img
            return imgs[0] if imgs else None
        img = self.images.filter(is_primary=True).first()
        return img or self.images.first()

    @property
    def average_rating(self):
        """Return average approved rating (uses prefetched cache if available)."""
        if hasattr(self, '_prefetched_objects_cache') and 'reviews' in self._prefetched_objects_cache:
            approved = [r.rating for r in self._prefetched_objects_cache['reviews'] if r.is_approved]
            return round(sum(approved) / len(approved), 1) if approved else 0
        reviews = self.reviews.filter(is_approved=True)
        if reviews.exists():
            return round(reviews.aggregate(avg=models.Avg('rating'))['avg'], 1)
        return 0

    @property
    def review_count(self):
        """Return count of approved reviews (uses prefetched cache if available)."""
        if hasattr(self, '_prefetched_objects_cache') and 'reviews' in self._prefetched_objects_cache:
            return sum(1 for r in self._prefetched_objects_cache['reviews'] if r.is_approved)
        return self.reviews.filter(is_approved=True).count()


class GameImage(models.Model):
    """Image gallery for a game (multiple images per game)."""
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='uploads/games/')
    is_primary = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Game Image"
        verbose_name_plural = "Game Images"

    def __str__(self):
        return f"Image for {self.game.name} {'(Primary)' if self.is_primary else ''}"


# ═══════════════════════════════════════════════
# USER PROFILE
# ═══════════════════════════════════════════════

class UserProfile(models.Model):
    """Extended profile linked to Django's built-in User."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True)
    profile_pic = models.ImageField(upload_to='uploads/profiles/', blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"

    def __str__(self):
        return f"Profile: {self.user.username}"


# ═══════════════════════════════════════════════
# BOOKING & PAYMENT
# ═══════════════════════════════════════════════

class Booking(models.Model):
    """A booking/reservation for a game slot."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='bookings')
    booking_date = models.DateField()
    slot_time = models.TimeField()
    seats_count = models.PositiveIntegerField(default=1)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        # Note: Slot uniqueness is enforced at the application level in views.py
        # (MongoDB does not support multi-field DB-level unique constraints the same way as SQL)

    def __str__(self):
        return f"Booking #{self.pk} — {self.game.name} on {self.booking_date} at {self.slot_time}"


class Payment(models.Model):
    """Payment record linked to a booking."""
    METHOD_CHOICES = [
        ('card', 'Credit/Debit Card'),
        ('upi', 'UPI'),
        ('wallet', 'Wallet'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=METHOD_CHOICES, default='card')
    transaction_id = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    paid_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-paid_at']

    def __str__(self):
        return f"Payment {self.transaction_id} — ₹{self.amount} ({self.status})"


# ═══════════════════════════════════════════════
# REVIEW & CONTACT
# ═══════════════════════════════════════════════

class Review(models.Model):
    """User review for a game (only for completed bookings)."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        # unique_together enforced at the application level for MongoDB compatibility

    def __str__(self):
        return f"{self.user.username} → {self.game.name} ({self.rating}★)"


class ContactUs(models.Model):
    """Contact form submissions."""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_replied = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Contact Us"
        verbose_name_plural = "Contact Us"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.subject} — {self.name}"
