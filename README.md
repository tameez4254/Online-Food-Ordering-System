# 🍔 Foodie — Full-Stack Online Food Ordering System

A modern, responsive, full-stack food delivery web application built with **Python**, **Flask**, **SQLite**, **HTML5/CSS3/JavaScript**, and **Bootstrap 5**.

![Foodie App Preview](app/static/images/hero_food.jpg)

---

## 🌟 Key Features

- **🔐 User Authentication & Profiles**:
  - Secure registration and login using Werkzeug password hashing.
  - Session-based user persistence via Flask-Login.
  - Profile management (name, phone, delivery address, geolocation).
  - Role-based account structure (`customer` and `admin`).

- **📍 Location-Based Restaurant Search**:
  - Real-time location detection using the browser Geolocation API.
  - Accurate distance calculation using the mathematical **Haversine formula**.
  - Dynamic filtering by cuisine type (Indian, Chinese, Italian, American, North Indian).
  - Sorting by rating, delivery time, distance, or minimum order requirement.

- **🍽️ Restaurant & Menu Browsing**:
  - Multi-restaurant catalog with ratings, delivery fees, minimum order amounts, and operating status.
  - Categorized menu pages with smooth sticky-nav category jumping.
  - Dietary markers (Veg 🟢 / Non-Veg 🔴) on all menu items.
  - Unique high-resolution imagery for every dish and restaurant.

- **🛒 AJAX-Powered Shopping Cart**:
  - Seamless add, remove, and quantity adjustment without full page reloads.
  - Cross-restaurant conflict handling (alerts when adding items from a different restaurant with one-click resolution).
  - Real-time cart counter badge in the navigation bar.
  - Persistent cart state stored in SQLite database per user.

- **📦 Order Processing & Tracking**:
  - Streamlined checkout with delivery address selection, payment method choices (Cash on Delivery / Online Card / UPI), and special delivery instructions.
  - 5-stage live order status tracking (`Placed` ⏳ ➔ `Confirmed` ✅ ➔ `Preparing` 👨‍🍳 ➔ `On the Way` 🛵 ➔ `Delivered` 🏠).
  - Order cancellation support for pending orders.
  - Complete order history with itemized breakdowns and receipts.

- **🎨 Modern Design & UX**:
  - Custom CSS design system with curated typography, HSL color tokens, and micro-interactions.
  - Mobile-first responsive layouts.
  - Floating toast notification system for instant feedback.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.13, Flask 3.0.3, Flask-Login, Werkzeug |
| **Database** | SQLite3, raw SQL queries |
| **Frontend** | HTML5, CSS3, JavaScript (ES6+), Bootstrap 5.3, Bootstrap Icons |
| **Asset Generation** | Pillow (PIL) for graphics and food assets |

---

## 📁 Project Structure

```
Online food ordering system/
├── app/
│   ├── __init__.py               # Flask app factory and blueprint registration
│   ├── config.py                 # Configuration settings (Dev/Prod)
│   ├── helpers.py                # Database queries, Haversine formula, Flask-Login User model
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py               # Register, Login, Logout, Profile routes
│   │   ├── home.py               # Landing page, Restaurant search & filter
│   │   ├── restaurant.py         # Restaurant detail & categorized menu
│   │   ├── cart.py               # AJAX Cart CRUD operations
│   │   └── order.py              # Checkout, Order history, Detail & Cancel
│   ├── static/
│   │   ├── css/
│   │   │   └── main.css          # Design system, components, responsive styling
│   │   ├── js/
│   │   │   ├── main.js           # Toast system, flash alerts, animations
│   │   │   ├── cart.js           # AJAX cart handlers & dynamic badge updates
│   │   │   └── search.js         # Geolocation & filter handlers
│   │   └── images/               # Restaurant and individual dish images (food1-food28)
│   └── templates/
│       ├── base.html             # Master layout with responsive navbar & footer
│       ├── auth/
│       │   ├── login.html
│       │   ├── register.html
│       │   └── profile.html
│       ├── home/
│       │   └── index.html        # Landing page & search listing view
│       ├── restaurant/
│       │   └── detail.html       # Restaurant menu & ordering page
│       ├── cart/
│       │   └── cart.html         # Interactive cart view
│       ├── order/
│       │   ├── checkout.html     # Checkout & payment form
│       │   ├── history.html      # Past orders listing
│       │   └── detail.html       # Order tracker with 5-stage progress bar
│       └── errors/
│           ├── 404.html
│           └── 500.html
├── migrations/
│   └── init_db.py                # SQLite schema creation & seed data
├── generate_food_images.py       # Standalone asset generation script
├── food_ordering.db              # SQLite database file
├── requirements.txt              # Project dependencies
├── run.py                        # Application entry point
└── README.md
```

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have **Python 3.10+** installed on your system.

### 2. Clone / Open Directory
```bash
cd "c:/Online food ordering system"
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize & Seed Database
Create the database tables and populate sample restaurants, categories, and dishes:
```bash
python migrations/init_db.py
```

### 5. Generate Visual Assets *(Optional)*
Generate unique artwork for all 28 menu items:
```bash
python generate_food_images.py
```

### 6. Run the Application
```bash
python run.py
```
Open your browser and navigate to: **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

## 🔑 Demo Credentials

| Role | Email | Password |
|---|---|---|
| **Customer** | `customer@foodie.com` | `customer123` |
| **Admin** | `admin@foodie.com` | `admin123` |

*You can also create a new account anytime via the **Sign Up** page.*

---

## 🗄️ Database Schema

- **`users`**: Manages credentials, contact details, default delivery address, and geographic coordinates.
- **`restaurants`**: Stores restaurant info, cuisine type, address, coordinates, ratings, delivery fees, and minimum orders.
- **`categories`**: Menu sections belonging to restaurants (e.g., Starters, Biryani Specials, Pizzas, Curries).
- **`menu_items`**: Individual dishes with names, descriptions, prices, veg/non-veg tags, and images.
- **`cart_items`**: User-associated active shopping cart entries.
- **`orders`**: Completed transactions with status progression, delivery address, payment method, and timestamps.
- **`order_items`**: Historic snapshots of items included within an order.

---

## 📝 License
This project is open source and available under the [MIT License](LICENSE).
