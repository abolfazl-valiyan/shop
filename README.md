# 🛍️ Shop E-Commerce Web Application

[![Django Version](https://img.shields.io/badge/Django-5.2-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Zarinpal](https://img.shields.io/badge/Payment-Zarinpal-FFA400?style=for-the-badge)](https://www.zarinpal.com/)
[![Kavenegar](https://img.shields.io/badge/SMS-Kavenegar-1C9DE0?style=for-the-badge)](https://kavenegar.com/)

A fully featured **e-commerce web application** for an online shop, built with **Django 5.2** and **PostgreSQL**. The system manages a product catalog with categories, galleries and specifications, a session-driven **shopping cart** with weight-based shipping cost calculation, phone-based **OTP authentication**, order tracking, and end-to-end **Zarinpal payment gateway** integration with automatic stock reconciliation.

Designed with modularity in mind, each subsystem is encapsulated as a standalone Django app, making the system highly scaleable and clean.

---

## 🗺️ System Architecture & Domain Modeling

This project follows a modular, app-per-domain approach. The core entities and their relations are mapped below:

```mermaid
erDiagram
    SHOP_USER ||--o{ ORDER : "places"
    SHOP_USER {
        string phone
        string first_name
        string last_name
        string address
        bool is_staff
        bool is_active
    }

    CATEGORY ||--o{ PRODUCT : "contains"
    CATEGORY {
        string name
        string slug
        string image
    }

    PRODUCT ||--o{ IMAGE : "has gallery"
    PRODUCT ||--o{ PRODUCT_FEATURE : "describes specs"
    PRODUCT ||--o{ ORDER_ITEM : "sold as"
    PRODUCT {
        string name
        string slug
        int price
        int off
        int new_price
        int inventory
        int weight
    }

    ORDER ||--|{ ORDER_ITEM : "contains"
    ORDER {
        string first_name
        string last_name
        string phone
        string address
        string postal_code
        string province
        string city
        bool paid
    }

    CONTACT_MESSAGE {
        string name
        string surname
        string email
        string subject
        string message
    }
```

---

## 🚀 Key Modules & Capabilities

### 🔐 1. Users & Authentication (`account`)
* **Custom Phone-Based User Model**: Replaces the default Django user with `ShopUser`, an `AbstractBaseUser` implementation that authenticates with a unique `phone` number and stores `first_name`, `last_name`, and `address` profile details.
* **Passwordless OTP Login**: A six-digit verification code flow; existing users are pulled up by phone number while new users are created automatically during code confirmation.
* **Admin Integration**: Custom creation/change forms with strict phone validation (`09` prefix, `11` digits) and a tailored `UserAdmin` configuration.

### 🛍️ 2. Storefront & Catalog (`myshop`)
* **Category & Product Catalog**: Slug-based category filtering, product detail pages with `id` + `slug` URLs, rich descriptions, inventory counts, and weight tracking.
* **Smart Pricing**: Base `price`, discount `off`, and an automatically calculated `new_price` kept in sync by a Django `pre_save` signal, plus a custom template filter rendering thousand-separated prices.
* **Product Galleries & Features**: Multiple `Image` embeds per product and flexible name/value `ProductFeature` rows.
* **Ranked Home Sections**: Trending products ranked by sold quantity alongside top-discounted products (largest `price` → `new_price` gap).
* **Fuzzy Search**: PostgreSQL `TrigramSimilarity` matching across product names and category names.
* **Contact Form**: AJAX-powered contact form persisting `ContactMessage` records.

### 🛒 3. Shopping Cart (`cart`)
* **Session-Based Cart**: Cart state stored in the Django session with add, decrease, remove, and clear operations.
* **Weight-Based Shipping**: Shipping cost derived from the cumulative product weight held in the cart.
* **Seamless AJAX**: Add-to-cart, quantity updates, and item removal handled via JSON responses without page reloads.
* **Login Merge**: On first login the anonymous cart is merged into an existing unpaid order (or a fresh one) and flagged to prevent duplicate merges.

### 📦 4. Orders, Checkout & Payments (`orders`)
* **Delivery Details**: Full shipping information — name, phone, address, postal code, province, and city.
* **Cost Calculation**: Total, post (shipping), and final costs computed per order from item prices and weights.
* **Zarinpal Gateway**: Payment-request → StartPay redirect → verification flow, with a sandbox toggle via `settings.SANDBOX` and per-order `RefID` tracking.
* **Stock Reconciliation**: Product inventory decremented automatically once payment is verified.
* **Tracking & Export**: Order list/detail pages and an admin action exporting orders to Excel (`.xlsx`) via `openpyxl`.

---

## 🛠️ Tech Stack & Dependencies

* **Core Engine**: Django `5.2` & Python `3.12`
* **Database**: PostgreSQL via `psycopg2-binary` (`2.9.10`), enabling native Django PostgreSQL search (trigram).
* **Image Handling**: Pillow (`11.2.0`) for product and category image uploads.
* **OTP SMS**: Kavenegar (`1.1.2`) template-based verification lookups (`verify_lookup`).
* **Payment Gateway**: Zarinpal WebGate consumed through Requests (`2.32.3`).
* **Frontend**: Vendored Bootstrap, FontAwesome, OWL Carousel, Swiper, and SweetAlert2, with `django-widget-tweaks` (`1.5.0`) for clean form rendering.
* **Utilities**: `openpyxl` (`3.2.0b1`) for Excel order exports, `django.contrib.humanize`, and a custom price template filter.

---

## 📂 Project Structure

```text
shop/
├── account/                   # Custom phone-based User model, forms & admin
├── myshop/                    # Catalog, categories, search & contact
│   ├── templatetags/          # Custom price template filters
│   └── templates/             # Storefront UI templates
├── cart/                      # Session-based cart & shipping engine
│   ├── common/                # Kavenegar SMS gateway helper
│   └── templates/             # Cart detail template
├── orders/                    # Ordering, OTP login & Zarinpal gateway
│   └── templates/             # Checkout, payment & verification templates
├── shop/                      # Main configuration, URLs & WSGI/ASGI entry points
├── static/                    # CSS, JS, images & vendor libraries
├── media/                     # Uploaded product & category images
├── manage.py                  # Django management entry point
└── requirements.txt           # PIP dependencies manifest
```

---

## ⚡ Getting Started

### Option A: Local Setup (Native Python & PostgreSQL)

1. **Clone the repository and enter the directory**:
   ```bash
   cd shop
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Create the PostgreSQL database** to match the `DATABASES` block in `shop/settings.py` (database `shop`, user `shop_admin`, port `5432`):
   ```sql
   CREATE DATABASE shop;
   CREATE USER shop_admin WITH PASSWORD 'your_password_here';
   GRANT ALL PRIVILEGES ON DATABASE shop TO shop_admin;
   ```

5. **Run migrations and start the server**:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```
   *Access the storefront at [http://127.0.0.1:8000/](http://127.0.0.1:8000/)*

6. **Create a superuser (identified by phone number) to manage the site**:
   ```bash
   python manage.py createsuperuser
   ```
   *Access the Django Admin at [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)*

---

### Option B: Payment & SMS Gateway Configuration

The checkout flow requires a configured Zarinpal merchant and an OTP provider:

1. **Zarinpal (Payment Gateway)**: Set your merchant ID in `shop/settings.py`:
   - `MERCHANT` — your Zarinpal MerchantID (currently an empty string).
   - `SANDBOX` — set to `True` to use the Zarinpal sandbox environment during development.

2. **Kavenegar (OTP SMS)**: Provide your Kavenegar API key in `cart/common/KaveSms.py` and uncomment the `send_sms_with_template(...)` calls in `orders/views.py` to dispatch real verification codes.

3. **Payment Callback**: The `CallbackURL` used by Zarinpal is defined in `orders/views.py` (`http://127.0.0.1:8000/orders/verify/` by default) — point it to a public address in production.

---

## 🔐 Authentication & Payment Flow

### 1. Phone Verification (OTP Request)

Send your phone number to the verification endpoint:

```http
POST /orders/verify-phone/
phone=09123456789
```

A six-digit verification code is generated and stored in the session (dispatched via Kavenegar when configured).

### 2. Code Confirmation & Login

Confirm the received code:

```http
POST /orders/verify-code/
code=123456
```

Upon success the matching `ShopUser` is fetched or auto-created, any anonymous cart items are merged into an unpaid order, and the user is logged in.

### 3. Checkout & Zarinpal Payment Flow

1. The buyer submits delivery details at `/orders/create-order/`, which persists the `Order` and its `OrderItem` rows.
2. `/orders/request/` sends a payment request to Zarinpal:
   ```json
   {
     "MerchantID": "your-merchant-id",
     "Amount": 1250000,
     "Description": "Product name, ...",
     "Phone": "09123456789",
     "CallbackURL": "http://127.0.0.1:8000/orders/verify/"
   }
   ```
3. Zarinpal redirects the buyer to its secure StartPay page and calls back to `/orders/verify/?Authority=...`.
4. The verification endpoint confirms the transaction, records the returned `RefID`, decrements product inventory, and marks the order as `paid`.

---

## 🧪 Localization & Time

Designed with a Farsi-speaking storefront in mind:
* **Timezone**: Configured to `UTC` for consistent timestamp storage (`shop/settings.py`).
* **Locale**: Django default translation configuration (`en-us`).
* **Interface**: The storefront templates (home, product pages, cart, checkout, and verification screens) are authored directly in Farsi (Persian).

---

## 📝 License

This repository does not currently include a license file.