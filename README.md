<div align="center">

  <img src="static/images/logo.svg" alt="Gaming Zone Logo" width="120" />

  # 🎮 Gaming Zone Booking System

  **A modern, high-performance web platform for browsing games and booking real-time gaming zone arena slots.**

  [![Django](https://img.shields.io/badge/Django-5.0+-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
  [![MongoDB](https://img.shields.io/badge/MongoDB-4.7+-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/)
  [![Python](https://img.shields.io/badge/Python-3.13+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
  [![Stripe](https://img.shields.io/badge/Stripe-Integration-6366F1?style=for-the-badge&logo=stripe&logoColor=white)](https://stripe.com/)
  [![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com/)

</div>

---

## 🌟 Overview

**Gaming Zone Booking System** is an end-to-end web application built for modern gaming centers, esports arenas, and VR lounges. It enables gamers to discover popular gaming titles, check real-time console/seat availability across city branches, book time slots, and pay securely.

Designed with a sleek **Cyberpunk Dark Theme**, glassmorphism cards, neon accents (`#00d4ff`), and ultra-fast page response times.

---

## ✨ Key Features

### 🕹️ Gamer Experience
- **Interactive Game Catalog**: Filter games by categories (VR, Racing, Arcade, Console, PC), city branches, and price range.
- **Real-Time Search**: Instant search matching game titles, genres, and descriptions.
- **Seamless Slot Booking**: Select booking date, view live slot availability, and choose total seats/consoles.
- **Multi-Method Checkout**: Secure payments powered by **Stripe API**, Credit/Debit Card, UPI, and Digital Wallets.
- **User Dashboard**: Track active reservations, view past booking history, update profiles, and manage reviews.
- **Star Rating & Reviews**: Leave feedback and rating scores for played games.

### 🛡️ Admin & Staff Operations
- **Staff Control Panel**: Dedicated staff dashboard for monitoring revenue stats, total bookings, and user accounts.
- **Branch & Inventory Management**: Organize games by cities, manage available slots, and update seat limits.

### ⚡ Performance & Design
- **N+1 Query Optimized**: Prefetched database queries reducing DB round-trips by over 80%.
- **Zero-Redirect Contact Form**: Integrated AJAX Formspree submission with live progress feedback.
- **GPU Hardware Accelerated UI**: Smooth scroll animations with AOS and hardware-composited glass visual cards.

---

## 🏗️ Tech Stack & Architecture

| Layer | Technology Used |
| :--- | :--- |
| **Backend Framework** | Django 5.0+ (Python 3.13) |
| **Database** | MongoDB Atlas via `django-mongodb-backend` & `pymongo` |
| **Payment Gateway** | Stripe API |
| **Form Handling** | Formspree Async AJAX |
| **Frontend Styling** | Vanilla CSS3, Bootstrap 5.3, Font Awesome 6 |
| **Animations** | AOS (Animate On Scroll), GSAP |

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- **Python 3.13+** installed
- **MongoDB Atlas** or local MongoDB database
- **Git**

### 2. Clone the Repository
```bash
git clone https://github.com/hirendomadiya/game-zone.git
cd game-zone
```

### 3. Set Up Virtual Environment
```bash
python -m venv .venv

# On Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# On Linux / macOS
source .venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables
Create a `.env` file in the root directory (refer to `.env.example`):
```env
SECRET_KEY=your_django_secret_key
DEBUG=True

MONGODB_USERNAME=your_mongodb_username
MONGODB_PASSWORD=your_mongodb_password
MONGODB_URI=mongodb+srv://user:password@cluster.mongodb.net

STRIPE_PUBLIC_KEY=pk_test_your_stripe_public_key
STRIPE_SECRET_KEY=sk_test_your_stripe_secret_key
```

### 6. Run Database System Checks & Start Server
```bash
# Verify system configuration
python manage.py check

# Run Django development server
python manage.py runserver
```
Visit **`http://127.0.0.1:8000`** in your browser to view the application.

---

## 📂 Project Structure

```text
game-zone/
├── gaming_zone_booking/   # Core Django project settings & URL routing
├── myapp/                 # Application models, views, forms, & business logic
│   ├── management/        # Custom management commands
│   ├── migrations/        # Database migration files
│   ├── models.py          # MongoDB schemas (Game, Category, Booking, Review, etc.)
│   ├── views.py           # Optimized view controllers
│   └── urls.py            # Route mappings
├── static/                # Static assets (CSS, JS, SVG logos)
│   ├── css/style.css      # Master stylesheet (Cyberpunk design tokens)
│   ├── js/main.js         # Smooth scroll & interactive handlers
│   └── images/            # SVG logos & branding assets
├── templates/             # HTML5 Django templates
│   ├── auth/              # Sign in & Register pages
│   ├── booking/           # Slot selection & Payment checkout flow
│   ├── games/             # Game catalog & detail pages
│   ├── base.html          # Base layout template with header logo
│   └── index.html         # Hero landing page
├── .env.example           # Environment configuration template
├── manage.py              # Django CLI entrypoint
└── requirements.txt       # Python project dependencies
```

---

## 🔒 Security Best Practices

- Secret keys, DB credentials, and Stripe API keys are strictly loaded via `.env` environment variables.
- Sensitive environment files (`.env`) and virtual environments (`.venv/`) are excluded via `.gitignore`.

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!  
Feel free to check the [issues page](https://github.com/hirendomadiya/game-zone/issues).

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

<div align="center">
  <sub>Built with ❤️ for Gamers</sub>
</div>
