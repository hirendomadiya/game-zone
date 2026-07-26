/* ═══════════════════════════════════════════════════════
   GAMING ZONE BOOKING SYSTEM — MAIN JAVASCRIPT
   AOS init, GSAP animations, navbar scroll, counters,
   form validation, page transitions, toasts
   ═══════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', function () {

    // ── AOS (Animate On Scroll) Init ──
    if (typeof AOS !== 'undefined') {
        AOS.init({
            duration: 800,
            easing: 'ease-out-cubic',
            once: true,
            offset: 80,
            delay: 0,
        });
    }

    // ── GSAP Hero Text Animation ──
    if (typeof gsap !== 'undefined') {
        const heroTitle = document.getElementById('heroTitle');
        if (heroTitle) {
            gsap.from('.hero-badge', { opacity: 0, y: -30, duration: 0.8, delay: 0.2 });
            gsap.from('.hero-title .line-1', { opacity: 0, y: 50, duration: 0.8, delay: 0.4 });
            gsap.from('.hero-title .line-2', { opacity: 0, y: 50, duration: 0.8, delay: 0.6 });

            // Floating cards animation
            gsap.to('.floating-card.card-1', {
                y: -15, duration: 2, repeat: -1, yoyo: true, ease: 'power1.inOut'
            });
            gsap.to('.floating-card.card-2', {
                y: -20, duration: 2.5, repeat: -1, yoyo: true, ease: 'power1.inOut', delay: 0.5
            });
            gsap.to('.floating-card.card-3', {
                y: -12, duration: 2.2, repeat: -1, yoyo: true, ease: 'power1.inOut', delay: 1
            });
        }
    }

    // ── Navbar Scroll Shrink ──
    const navbar = document.getElementById('mainNavbar');
    if (navbar) {
        window.addEventListener('scroll', function () {
            if (window.scrollY > 50) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
        });
    }

    // ── Animated Counters ──
    const counters = document.querySelectorAll('.counter');
    if (counters.length > 0) {
        const observerOptions = { threshold: 0.5 };
        const counterObserver = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    const counter = entry.target;
                    const target = parseInt(counter.getAttribute('data-target')) || 0;
                    animateCounter(counter, target);
                    counterObserver.unobserve(counter);
                }
            });
        }, observerOptions);

        counters.forEach(function (counter) {
            counterObserver.observe(counter);
        });
    }

    function animateCounter(element, target) {
        let current = 0;
        const increment = target / 60;
        const duration = 1500;
        const stepTime = duration / 60;

        const timer = setInterval(function () {
            current += increment;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            element.textContent = Math.round(current).toLocaleString();
        }, stepTime);
    }

    // ── Auto-dismiss Toasts ──
    const toasts = document.querySelectorAll('.toast');
    toasts.forEach(function (toast) {
        // Use Bootstrap's toast with auto-hide
        var bsToast = new bootstrap.Toast(toast, { autohide: true, delay: 4000 });
        bsToast.show();
    });

    // ── Page Transition ──
    const overlay = document.getElementById('pageTransition');
    const internalLinks = document.querySelectorAll('a[href^="/"]');
    internalLinks.forEach(function (link) {
        // Skip links that open in new tab, are anchors, or AJAX
        if (link.target === '_blank' || link.getAttribute('href').startsWith('#')) return;
        if (link.getAttribute('onclick')) return; // skip links with onclick handlers

        link.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            if (href === window.location.pathname) return;

            e.preventDefault();
            if (overlay) {
                overlay.classList.add('active');
                setTimeout(function () {
                    window.location.href = href;
                }, 300);
            } else {
                window.location.href = href;
            }
        });
    });

    // Remove transition overlay on load
    if (overlay) {
        overlay.classList.remove('active');
    }

    // ── Form Validation with Shake Animation ──
    const forms = document.querySelectorAll('form');
    forms.forEach(function (form) {
        form.addEventListener('submit', function (e) {
            const requiredFields = form.querySelectorAll('[required]');
            let isValid = true;

            requiredFields.forEach(function (field) {
                if (!field.value.trim()) {
                    isValid = false;
                    field.classList.add('is-invalid');
                    field.style.animation = 'shake 0.5s ease-in-out';
                    setTimeout(function () {
                        field.style.animation = '';
                    }, 500);
                } else {
                    field.classList.remove('is-invalid');
                }
            });

            if (!isValid) {
                e.preventDefault();
            }
        });
    });

    // Clear validation state on input
    document.querySelectorAll('.form-control, .form-select').forEach(function (input) {
        input.addEventListener('input', function () {
            this.classList.remove('is-invalid');
        });
    });

    // ── Hero Particles (subtle floating dots) ──
    const particlesContainer = document.getElementById('heroParticles');
    if (particlesContainer) {
        for (let i = 0; i < 30; i++) {
            const particle = document.createElement('div');
            particle.className = 'hero-particle';
            particle.style.cssText = `
                position: absolute;
                width: ${Math.random() * 4 + 1}px;
                height: ${Math.random() * 4 + 1}px;
                background: rgba(0, 212, 255, ${Math.random() * 0.3 + 0.1});
                border-radius: 50%;
                top: ${Math.random() * 100}%;
                left: ${Math.random() * 100}%;
                animation: float ${Math.random() * 6 + 4}s ease-in-out infinite;
                animation-delay: ${Math.random() * 4}s;
            `;
            particlesContainer.appendChild(particle);
        }
    }

    // ── Smooth Scroll for Anchor Links ──
    document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
        anchor.addEventListener('click', function (e) {
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });

    // ── Button Ripple Effect ──
    document.querySelectorAll('.btn-ripple').forEach(function (btn) {
        btn.addEventListener('click', function (e) {
            const rect = btn.getBoundingClientRect();
            const ripple = document.createElement('span');
            const size = Math.max(rect.width, rect.height);
            ripple.style.cssText = `
                position: absolute;
                width: ${size}px;
                height: ${size}px;
                border-radius: 50%;
                background: rgba(255, 255, 255, 0.3);
                top: ${e.clientY - rect.top - size / 2}px;
                left: ${e.clientX - rect.left - size / 2}px;
                transform: scale(0);
                animation: ripple-animation 0.6s ease-out;
                pointer-events: none;
            `;

            btn.style.position = 'relative';
            btn.style.overflow = 'hidden';
            btn.appendChild(ripple);

            setTimeout(function () {
                ripple.remove();
            }, 600);
        });
    });

    // Add ripple animation keyframes dynamically
    if (!document.getElementById('ripple-style')) {
        const style = document.createElement('style');
        style.id = 'ripple-style';
        style.textContent = `
            @keyframes ripple-animation {
                to { transform: scale(4); opacity: 0; }
            }
        `;
        document.head.appendChild(style);
    }

});
