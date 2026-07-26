"""
Management command to seed demo data for testing.
Usage: python manage.py seed_data
"""
import random
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from myapp.models import (
    Country, State, City, Category, Game,
    Booking, Payment, Review, ContactUs
)
from myapp.utils import generate_transaction_id
import datetime


class Command(BaseCommand):
    help = 'Seed the database with demo data for testing'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('[*] Seeding Gaming Zone Booking System...'))

        # ── Countries ──
        self.stdout.write('  Creating countries...')
        india = Country.objects.get_or_create(name='India', code='IN')[0]
        usa = Country.objects.get_or_create(name='United States', code='US')[0]
        uk = Country.objects.get_or_create(name='United Kingdom', code='UK')[0]

        # ── States ──
        self.stdout.write('  Creating states...')
        maharashtra = State.objects.get_or_create(name='Maharashtra', country=india)[0]
        karnataka = State.objects.get_or_create(name='Karnataka', country=india)[0]
        delhi_state = State.objects.get_or_create(name='Delhi', country=india)[0]
        tamil_nadu = State.objects.get_or_create(name='Tamil Nadu', country=india)[0]
        california = State.objects.get_or_create(name='California', country=usa)[0]
        new_york_state = State.objects.get_or_create(name='New York', country=usa)[0]
        england = State.objects.get_or_create(name='England', country=uk)[0]

        # ── Cities ──
        self.stdout.write('  Creating cities...')
        mumbai = City.objects.get_or_create(name='Mumbai', state=maharashtra)[0]
        pune = City.objects.get_or_create(name='Pune', state=maharashtra)[0]
        bangalore = City.objects.get_or_create(name='Bangalore', state=karnataka)[0]
        delhi = City.objects.get_or_create(name='New Delhi', state=delhi_state)[0]
        chennai = City.objects.get_or_create(name='Chennai', state=tamil_nadu)[0]
        sf = City.objects.get_or_create(name='San Francisco', state=california)[0]
        nyc = City.objects.get_or_create(name='New York City', state=new_york_state)[0]
        london = City.objects.get_or_create(name='London', state=england)[0]

        # ── Categories ──
        self.stdout.write('  Creating categories...')
        categories_data = [
            ('Racing', 'High-speed racing experiences with realistic simulators and VR headsets.', 'fas fa-car'),
            ('Shooting', 'Action-packed FPS and TPS games with immersive sound systems.', 'fas fa-crosshairs'),
            ('VR Experience', 'Virtual Reality gaming — explore new worlds and dimensions.', 'fas fa-vr-cardboard'),
            ('Arcade', 'Classic arcade machines and modern retro-style games.', 'fas fa-ghost'),
            ('Sports', 'Virtual sports including FIFA, NBA, Cricket, and Tennis.', 'fas fa-futbol'),
            ('Multiplayer', 'Team-based multiplayer battles and co-op adventures.', 'fas fa-users'),
        ]
        categories = {}
        for name, desc, icon in categories_data:
            cat, _ = Category.objects.get_or_create(
                name=name, defaults={'description': desc, 'icon': icon}
            )
            categories[name] = cat

        # ── Games ──
        self.stdout.write('  Creating games...')
        games_data = [
            ('Velocity Rush', 'Racing', 'Experience the thrill of high-speed racing with ultra-realistic simulators. Feel every turn, drift, and overtake with our motion-equipped seats and surround sound.', 500, 60, mumbai, 6),
            ('Neon Racer VR', 'Racing', 'Race through futuristic neon-lit cities in VR. Choose from 50+ cars and 20+ tracks. Multiplayer mode available for up to 4 players.', 700, 45, bangalore, 4),
            ('Tactical Ops', 'Shooting', 'Squad-based tactical shooter on 4K monitors. Team up with friends for intense 5v5 battles. Professional gaming peripherals provided.', 400, 60, mumbai, 8),
            ('Zombie Outbreak', 'Shooting', 'Survive the zombie apocalypse in this co-op survival shooter. VR headsets available for the ultimate fear experience.', 600, 45, delhi, 4),
            ('Virtual Horizons', 'VR Experience', 'Explore breathtaking virtual worlds — from underwater oceans to outer space. Suitable for all ages.', 800, 30, bangalore, 2),
            ('VR Escape Room', 'VR Experience', 'Solve puzzles and escape within 30 minutes. Multiple themed rooms available: Haunted House, Space Station, Ancient Temple.', 900, 30, pune, 4),
            ('Retro Arcade Zone', 'Arcade', 'Classic Pac-Man, Space Invaders, Donkey Kong, and 50+ retro arcade machines. Tokens included in booking.', 300, 60, mumbai, 10),
            ('Pinball Paradise', 'Arcade', 'Premium pinball machines from classic to modern. Over 20 machines to choose from.', 250, 60, chennai, 8),
            ('FIFA Championship', 'Sports', 'Latest FIFA on PS5 with 4K displays. Tournament mode available for groups. Compete for prizes!', 350, 60, delhi, 8),
            ('Cricket VR', 'Sports', 'Experience cricket in VR — bat against real bowler recordings. Perfect your technique!', 550, 30, bangalore, 2),
            ('Battle Royale Arena', 'Multiplayer', 'Custom LAN setup for Fortnite/PUBG/Apex. 20 stations for ultimate battle royale tournaments.', 450, 60, mumbai, 20),
            ('Dungeon Crawlers', 'Multiplayer', 'Co-op dungeon crawler RPG on a massive shared screen. Team up as a party of 4 to defeat bosses.', 500, 45, pune, 4),
            ('Space Sim Pro', 'VR Experience', 'Pilot a spaceship through asteroid fields and space battles. Full motion seat included.', 1000, 30, sf, 2),
            ('Street Fighter Arena', 'Arcade', 'Tournament-grade Street Fighter cabinets. Weekly ranked competitions with prizes.', 300, 30, nyc, 8),
            ('F1 Simulator Pro', 'Racing', 'Professional Formula 1 simulator with hydraulic motion platform. Feel the G-forces!', 1200, 30, london, 2),
            ('Laser Tag VR', 'Shooting', 'Laser tag reimagined in VR. 500 sqft virtual arena with haptic feedback vests.', 650, 30, chennai, 8),
        ]

        created_games = []
        for name, cat_name, desc, price, duration, city, seats in games_data:
            game, created = Game.objects.get_or_create(
                name=name,
                defaults={
                    'category': categories[cat_name],
                    'description': desc,
                    'price_per_slot': price,
                    'duration_minutes': duration,
                    'city': city,
                    'is_available': True,
                    'max_seats': seats,
                }
            )
            created_games.append(game)

        # ── Demo Users ──
        self.stdout.write('  Creating demo users...')
        demo_users = []
        users_data = [
            ('gamer1', 'gamer1@example.com', 'Rahul', 'Sharma', 'testpass123'),
            ('gamer2', 'gamer2@example.com', 'Priya', 'Patel', 'testpass123'),
            ('gamer3', 'gamer3@example.com', 'Amit', 'Kumar', 'testpass123'),
            ('gamer4', 'gamer4@example.com', 'Sarah', 'Johnson', 'testpass123'),
            ('gamer5', 'gamer5@example.com', 'Mike', 'Wilson', 'testpass123'),
        ]
        for username, email, first_name, last_name, password in users_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name,
                }
            )
            if created:
                user.set_password(password)
                user.save()
            demo_users.append(user)

        # ── Demo Bookings ──
        self.stdout.write('  Creating demo bookings...')
        today = datetime.date.today()
        statuses = ['completed', 'confirmed', 'completed', 'completed']
        slot_hours = [10, 11, 13, 14, 15, 16, 17, 18, 19, 20]

        for i, user in enumerate(demo_users[:4]):
            for j in range(3):
                game = random.choice(created_games)
                booking_date = today - datetime.timedelta(days=random.randint(1, 30))
                slot_time = datetime.time(random.choice(slot_hours), 0)
                seats = random.randint(1, min(4, game.max_seats))

                # Check if slot is already taken
                if Booking.objects.filter(game=game, booking_date=booking_date, slot_time=slot_time).exists():
                    continue

                status = random.choice(statuses)
                total = game.price_per_slot * seats

                booking = Booking.objects.create(
                    user=user,
                    game=game,
                    booking_date=booking_date,
                    slot_time=slot_time,
                    seats_count=seats,
                    total_amount=total,
                    status=status,
                )

                # Create payment for confirmed/completed bookings
                if status in ['confirmed', 'completed']:
                    Payment.objects.create(
                        booking=booking,
                        amount=total,
                        payment_method=random.choice(['card', 'upi', 'wallet']),
                        transaction_id=generate_transaction_id(),
                        status='success',
                    )

        # ── Demo Reviews ──
        self.stdout.write('  Creating demo reviews...')
        review_comments = [
            "Absolutely amazing experience! The VR setup was incredible and the staff were super helpful.",
            "Great gaming zone with modern equipment. Will definitely come back with friends.",
            "Fun time! The multiplayer arena was packed and the competition was intense.",
            "Good value for money. The racing simulator felt incredibly realistic.",
            "Loved the arcade section! Brought back so many childhood memories.",
            "Best gaming zone in the city. Clean, well-maintained, and great ambiance.",
            "The VR escape room was mind-blowing. Solved it with just 2 minutes to spare!",
            "Fantastic setup for tournaments. Organized my birthday party here — everyone loved it.",
        ]

        for user in demo_users[:4]:
            # Get completed bookings for this user
            completed_bookings = Booking.objects.filter(user=user, status='completed')
            games_reviewed = set()

            for booking in completed_bookings:
                if booking.game.id in games_reviewed:
                    continue
                if Review.objects.filter(user=user, game=booking.game).exists():
                    continue

                Review.objects.create(
                    user=user,
                    game=booking.game,
                    rating=random.randint(4, 5),
                    comment=random.choice(review_comments),
                    is_approved=True,
                )
                games_reviewed.add(booking.game.id)

        # ── Demo Contact Messages ──
        self.stdout.write('  Creating demo contact messages...')
        ContactUs.objects.get_or_create(
            name='Test User',
            email='test@example.com',
            subject='Booking Inquiry',
            defaults={
                'message': 'Hi, I wanted to know if you have any group discounts for birthday parties?',
                'is_replied': False,
            }
        )
        ContactUs.objects.get_or_create(
            name='Jane Doe',
            email='jane@example.com',
            subject='VR Equipment Question',
            defaults={
                'message': 'What VR headsets do you use? I have a prescription and want to check compatibility.',
                'is_replied': False,
            }
        )

        self.stdout.write(self.style.SUCCESS('\n[OK] Seeding complete!'))
        self.stdout.write(self.style.SUCCESS(f'   Countries: {Country.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'   States: {State.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'   Cities: {City.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'   Categories: {Category.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'   Games: {Game.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'   Users: {User.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'   Bookings: {Booking.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'   Reviews: {Review.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'\n[*] Demo login: username=gamer1, password=testpass123'))
