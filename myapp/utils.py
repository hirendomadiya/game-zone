"""
Utility functions — business logic helpers.
"""
import uuid
import datetime


def generate_transaction_id():
    """Generate a unique transaction ID for mock payments."""
    return f"TXN-{uuid.uuid4().hex[:12].upper()}"


def get_available_slots(game, date):
    """
    Return list of available time slots for a game on a given date.
    Slots are hourly from 10:00 AM to 10:00 PM.
    Excludes already-booked slots.
    """
    from .models import Booking

    all_slots = []
    for hour in range(10, 22):  # 10 AM to 9 PM (last slot starts at 9 PM)
        all_slots.append(datetime.time(hour, 0))

    # Find booked slots for this game on this date (only confirmed/pending)
    booked = Booking.objects.filter(
        game=game,
        booking_date=date,
        status__in=['pending', 'confirmed']
    ).values_list('slot_time', flat=True)

    booked_set = set(booked)
    available = [s for s in all_slots if s not in booked_set]
    return available


def calculate_total(game, seats_count):
    """Calculate total booking amount."""
    return game.price_per_slot * seats_count
