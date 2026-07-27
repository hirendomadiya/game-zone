"""
Management command: import_from_sqlite
Reads all data from db.sqlite3 and imports it into MongoDB.
"""
import sqlite3
import os
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from myapp.models import (
    Country, State, City, Category, Game, GameImage,
    UserProfile, Booking, Payment, Review, ContactUs
)
from django.conf import settings


class Command(BaseCommand):
    help = 'Import all data from db.sqlite3 into MongoDB'

    def handle(self, *args, **options):
        db_path = os.path.join(settings.BASE_DIR, 'db.sqlite3')
        if not os.path.exists(db_path):
            self.stderr.write(self.style.ERROR(f'db.sqlite3 not found at {db_path}'))
            return

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        country_map = {}
        state_map = {}
        city_map = {}
        category_map = {}
        game_map = {}
        user_map = {}
        booking_map = {}

        # 1. Countries
        self.stdout.write('Importing Countries...')
        Country.objects.all().delete()
        cur.execute("SELECT * FROM myapp_country")
        for r in cur.fetchall():
            obj = Country.objects.create(name=r['name'], code=r['code'])
            country_map[r['id']] = obj
        self.stdout.write(self.style.SUCCESS(f"  -> {len(country_map)} countries"))

        # 2. States
        self.stdout.write('Importing States...')
        State.objects.all().delete()
        cur.execute("SELECT * FROM myapp_state")
        for r in cur.fetchall():
            obj = State.objects.create(name=r['name'], country=country_map[r['country_id']])
            state_map[r['id']] = obj
        self.stdout.write(self.style.SUCCESS(f"  -> {len(state_map)} states"))

        # 3. Cities
        self.stdout.write('Importing Cities...')
        City.objects.all().delete()
        cur.execute("SELECT * FROM myapp_city")
        for r in cur.fetchall():
            obj = City.objects.create(name=r['name'], state=state_map[r['state_id']])
            city_map[r['id']] = obj
        self.stdout.write(self.style.SUCCESS(f"  -> {len(city_map)} cities"))

        # 4. Categories
        self.stdout.write('Importing Categories...')
        Category.objects.all().delete()
        cur.execute("SELECT * FROM myapp_category")
        for r in cur.fetchall():
            obj = Category.objects.create(
                name=r['name'],
                description=r['description'] or '',
                icon=r['icon'] or ''
            )
            category_map[r['id']] = obj
        self.stdout.write(self.style.SUCCESS(f"  -> {len(category_map)} categories"))

        # 5. Games
        self.stdout.write('Importing Games...')
        Game.objects.all().delete()
        cur.execute("SELECT * FROM myapp_game")
        for r in cur.fetchall():
            obj = Game.objects.create(
                name=r['name'],
                category=category_map[r['category_id']],
                description=r['description'] or '',
                price_per_slot=r['price_per_slot'],
                duration_minutes=r['duration_minutes'],
                city=city_map[r['city_id']],
                is_available=bool(r['is_available']),
                max_seats=r['max_seats'],
                created_at=r['created_at'],
            )
            game_map[r['id']] = obj
        self.stdout.write(self.style.SUCCESS(f"  -> {len(game_map)} games"))

        # 6. Game Images
        self.stdout.write('Importing Game Images...')
        GameImage.objects.all().delete()
        cur.execute("SELECT * FROM myapp_gameimage")
        count = 0
        for r in cur.fetchall():
            if r['game_id'] in game_map:
                GameImage.objects.create(
                    game=game_map[r['game_id']],
                    image=r['image'] or '',
                    is_primary=bool(r['is_primary'])
                )
                count += 1
        self.stdout.write(self.style.SUCCESS(f"  -> {count} game images"))

        # 7. Users
        self.stdout.write('Importing Users...')
        User.objects.filter(is_superuser=False).delete()
        cur.execute("SELECT * FROM auth_user ORDER BY id")
        for r in cur.fetchall():
            try:
                user = User.objects.create(
                    username=r['username'],
                    email=r['email'] or '',
                    first_name=r['first_name'] or '',
                    last_name=r['last_name'] or '',
                    password=r['password'],
                    is_staff=bool(r['is_staff']),
                    is_superuser=bool(r['is_superuser']),
                    is_active=bool(r['is_active']),
                    date_joined=r['date_joined'],
                    last_login=r['last_login'],
                )
                user_map[r['id']] = user
            except Exception as e:
                self.stdout.write(f"  ! Skipping user {r['username']}: {e}")
        self.stdout.write(self.style.SUCCESS(f"  -> {len(user_map)} users"))

        # 8. User Profiles
        self.stdout.write('Importing User Profiles...')
        UserProfile.objects.all().delete()
        cur.execute("SELECT * FROM myapp_userprofile")
        count = 0
        for r in cur.fetchall():
            if r['user_id'] in user_map:
                city = city_map.get(r['city_id']) if r['city_id'] else None
                UserProfile.objects.create(
                    user=user_map[r['user_id']],
                    phone=r['phone'] or '',
                    address=r['address'] or '',
                    profile_pic=r['profile_pic'] or '',
                    date_of_birth=r['date_of_birth'],
                    city=city
                )
                count += 1
        self.stdout.write(self.style.SUCCESS(f"  -> {count} user profiles"))

        # 9. Bookings
        self.stdout.write('Importing Bookings...')
        Booking.objects.all().delete()
        cur.execute("SELECT * FROM myapp_booking ORDER BY id")
        for r in cur.fetchall():
            if r['user_id'] in user_map and r['game_id'] in game_map:
                obj = Booking.objects.create(
                    user=user_map[r['user_id']],
                    game=game_map[r['game_id']],
                    booking_date=r['booking_date'],
                    slot_time=r['slot_time'],
                    seats_count=r['seats_count'],
                    total_amount=r['total_amount'],
                    status=r['status'],
                    created_at=r['created_at'],
                )
                booking_map[r['id']] = obj
        self.stdout.write(self.style.SUCCESS(f"  -> {len(booking_map)} bookings"))

        # 10. Payments
        self.stdout.write('Importing Payments...')
        Payment.objects.all().delete()
        cur.execute("SELECT * FROM myapp_payment")
        count = 0
        for r in cur.fetchall():
            if r['booking_id'] in booking_map:
                Payment.objects.create(
                    booking=booking_map[r['booking_id']],
                    amount=r['amount'],
                    payment_method=r['payment_method'],
                    transaction_id=r['transaction_id'],
                    status=r['status'],
                    paid_at=r['paid_at'],
                )
                count += 1
        self.stdout.write(self.style.SUCCESS(f"  -> {count} payments"))

        # 11. Reviews
        self.stdout.write('Importing Reviews...')
        Review.objects.all().delete()
        cur.execute("SELECT * FROM myapp_review")
        count = 0
        for r in cur.fetchall():
            if r['user_id'] in user_map and r['game_id'] in game_map:
                Review.objects.create(
                    user=user_map[r['user_id']],
                    game=game_map[r['game_id']],
                    rating=r['rating'],
                    comment=r['comment'] or '',
                    is_approved=bool(r['is_approved']),
                    created_at=r['created_at'],
                )
                count += 1
        self.stdout.write(self.style.SUCCESS(f"  -> {count} reviews"))

        # 12. Contact Us
        self.stdout.write('Importing Contact submissions...')
        ContactUs.objects.all().delete()
        cur.execute("SELECT * FROM myapp_contactus")
        count = 0
        for r in cur.fetchall():
            ContactUs.objects.create(
                name=r['name'],
                email=r['email'],
                subject=r['subject'],
                message=r['message'],
                is_replied=bool(r['is_replied']),
                created_at=r['created_at'],
            )
            count += 1
        self.stdout.write(self.style.SUCCESS(f"  -> {count} contact submissions"))

        conn.close()
        self.stdout.write(self.style.SUCCESS('\nAll data imported into MongoDB successfully!'))
