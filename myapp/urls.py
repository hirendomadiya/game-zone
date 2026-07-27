"""
URL patterns for myapp.
Uses 'str' type for MongoDB ObjectId primary keys (24-char hex strings).
"""
from django.urls import path, register_converter


class ObjectIdConverter:
    """Path converter that matches MongoDB ObjectId strings (24 hex chars)."""
    regex = '[0-9a-fA-F]{24}'

    def to_python(self, value):
        return value

    def to_url(self, value):
        return str(value)


try:
    register_converter(ObjectIdConverter, 'objectid')
except ValueError:
    pass

from . import views  # noqa: E402

urlpatterns = [
    # ── Public Pages ──
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    # ── Games ──
    path('games/', views.game_list, name='game_list'),
    path('games/<objectid:game_id>/', views.game_detail, name='game_detail'),

    # ── Booking Flow ──
    path('booking/<objectid:game_id>/', views.create_booking, name='create_booking'),
    path('booking/<objectid:game_id>/slots/', views.get_slots_api, name='get_slots_api'),
    path('payment/<objectid:booking_id>/', views.process_payment, name='process_payment'),
    path('booking/confirmation/<objectid:booking_id>/', views.booking_confirmation, name='booking_confirmation'),
    path('booking/cancel/<objectid:booking_id>/', views.cancel_booking, name='cancel_booking'),

    # ── Reviews ──
    path('review/<objectid:game_id>/', views.add_review, name='add_review'),

    # ── Auth ──
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # ── User Dashboard ──
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('dashboard/profile/', views.edit_profile, name='edit_profile'),

    # ── Staff Dashboard ──
    path('staff/dashboard/', views.staff_dashboard, name='staff_dashboard'),
]
