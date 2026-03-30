# LuxeShop — Django E-Commerce Store

A complete, production-ready Django 5 e-commerce website.

## Quick Start

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your database and Stripe credentials

# 4. Create PostgreSQL database
createdb ecommerce_db

# 5. Run migrations
python manage.py migrate

# 6. Create superuser
python manage.py createsuperuser

# 7. Collect static files
python manage.py collectstatic --noinput

# 8. Run development server
python manage.py runserver
```

## Environment Variables (.env)

| Variable | Description |
|----------|-------------|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | True for dev, False for production |
| `DB_NAME` | PostgreSQL database name |
| `DB_USER` | Database user |
| `DB_PASSWORD` | Database password |
| `STRIPE_PUBLISHABLE_KEY` | Stripe public key |
| `STRIPE_SECRET_KEY` | Stripe secret key |
| `STRIPE_WEBHOOK_SECRET` | Stripe webhook secret |
| `EMAIL_HOST_USER` | SMTP email address |
| `EMAIL_HOST_PASSWORD` | SMTP password |

## Stripe Setup

1. Create a Stripe account at stripe.com
2. Add your test keys to `.env`
3. For webhooks: `stripe listen --forward-to localhost:8000/payments/webhook/`

## Project Structure

```
ecommerce_store/
├── accounts/         # Auth, profiles, addresses
├── catalog/          # Products, categories, brands
├── cart/             # Cart, coupons
├── orders/           # Checkout, order management
├── payments/         # Stripe integration
├── dashboard/        # Customer & admin dashboards
├── wishlist/         # Product wishlists
├── reviews/          # Product reviews & ratings
├── blog/             # Blog/content marketing
├── core/             # Home, static pages, newsletter
├── templates/        # All HTML templates
└── static/           # CSS, JS, images
```

## Features

- Full product catalog with categories, brands, variants
- Shopping cart (session + DB based)
- Stripe Checkout payment flow
- Stripe webhook support
- Customer accounts, profiles, addresses
- Order management with status tracking
- Coupon/discount system
- Product reviews & ratings
- Wishlist
- Blog with categories
- Admin dashboard
- Newsletter subscription
- SEO-ready structure
- Mobile-first responsive design
- Custom 404/500 error pages

## Production Deployment

1. Set `DEBUG=False` in `.env`
2. Configure `ALLOWED_HOSTS`
3. Run `python manage.py collectstatic`
4. Use Gunicorn: `gunicorn ecommerce_store.wsgi`
5. Set up Nginx as reverse proxy
6. Configure SSL certificate
