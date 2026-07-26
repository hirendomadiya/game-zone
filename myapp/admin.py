"""
Django Admin — Register all models with customized ModelAdmin classes.
Matches the reference admin panel structure.
"""
from django.contrib import admin
from .models import (
    Country, State, City, Category, Game, GameImage,
    UserProfile, Booking, Payment, Review, ContactUs
)

# ──────────────────────────────────────────────
# ADMIN SITE CUSTOMIZATION
# ──────────────────────────────────────────────
admin.site.site_header = "Gaming Zone Booking — Admin"
admin.site.site_title = "Gaming Zone Admin"
admin.site.index_title = "Site Management"


# ═══════════════════════════════════════════════
# LOCATION ADMIN
# ═══════════════════════════════════════════════

@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name', 'code')
    list_filter = ('code',)


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ('name', 'country')
    search_fields = ('name',)
    list_filter = ('country',)


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('name', 'state', 'get_country')
    search_fields = ('name',)
    list_filter = ('state__country',)

    @admin.display(description='Country')
    def get_country(self, obj):
        return obj.state.country.name


# ═══════════════════════════════════════════════
# GAME ADMIN (with inline images)
# ═══════════════════════════════════════════════

class GameImageInline(admin.TabularInline):
    """Inline for managing game images directly inside Game admin."""
    model = GameImage
    extra = 1
    fields = ('image', 'is_primary')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'description')
    search_fields = ('name',)


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'city', 'price_per_slot', 'duration_minutes', 'is_available', 'created_at')
    list_filter = ('category', 'city', 'is_available')
    search_fields = ('name', 'description')
    list_editable = ('is_available',)
    inlines = [GameImageInline]
    readonly_fields = ('created_at',)


@admin.register(GameImage)
class GameImageAdmin(admin.ModelAdmin):
    list_display = ('game', 'is_primary', 'image')
    list_filter = ('is_primary', 'game')
    list_editable = ('is_primary',)


# ═══════════════════════════════════════════════
# USER PROFILE ADMIN
# ═══════════════════════════════════════════════

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'city', 'date_of_birth')
    search_fields = ('user__username', 'user__email', 'phone')
    list_filter = ('city',)


# ═══════════════════════════════════════════════
# BOOKING & PAYMENT ADMIN
# ═══════════════════════════════════════════════

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'game', 'booking_date', 'slot_time', 'seats_count', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'booking_date', 'game')
    search_fields = ('user__username', 'game__name')
    list_editable = ('status',)
    readonly_fields = ('created_at',)
    date_hierarchy = 'booking_date'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'booking', 'amount', 'payment_method', 'status', 'paid_at')
    list_filter = ('status', 'payment_method')
    search_fields = ('transaction_id', 'booking__user__username')
    list_editable = ('status',)
    readonly_fields = ('paid_at',)


# ═══════════════════════════════════════════════
# REVIEW & CONTACT ADMIN
# ═══════════════════════════════════════════════

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'game', 'rating', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'rating', 'game')
    search_fields = ('user__username', 'game__name', 'comment')
    list_editable = ('is_approved',)
    readonly_fields = ('created_at',)


@admin.register(ContactUs)
class ContactUsAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'is_replied', 'created_at')
    list_filter = ('is_replied',)
    search_fields = ('name', 'email', 'subject', 'message')
    list_editable = ('is_replied',)
    readonly_fields = ('created_at',)
