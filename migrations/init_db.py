import sqlite3
import os
import sys
import math
from datetime import datetime
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DB_PATH = os.path.join(BASE_DIR, 'food_ordering.db')

SCHEMA = '''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    phone TEXT,
    address TEXT,
    latitude REAL,
    longitude REAL,
    role TEXT DEFAULT 'customer',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS restaurants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    cuisine_type TEXT,
    address TEXT,
    city TEXT,
    latitude REAL,
    longitude REAL,
    phone TEXT,
    image_url TEXT,
    rating REAL DEFAULT 4.0,
    delivery_time INTEGER DEFAULT 30,
    min_order REAL DEFAULT 100.0,
    delivery_fee REAL DEFAULT 30.0,
    is_open INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    sort_order INTEGER DEFAULT 0,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS menu_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    restaurant_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    price REAL NOT NULL,
    image_url TEXT,
    is_veg INTEGER DEFAULT 0,
    is_available INTEGER DEFAULT 1,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS cart_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    menu_item_id INTEGER NOT NULL,
    restaurant_id INTEGER NOT NULL,
    quantity INTEGER DEFAULT 1,
    added_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (menu_item_id) REFERENCES menu_items(id) ON DELETE CASCADE,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    restaurant_id INTEGER NOT NULL,
    total_amount REAL NOT NULL,
    delivery_fee REAL DEFAULT 0,
    delivery_address TEXT NOT NULL,
    status TEXT DEFAULT 'pending',
    payment_method TEXT DEFAULT 'cod',
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
);

CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    menu_item_id INTEGER,
    name TEXT NOT NULL,
    price REAL NOT NULL,
    quantity INTEGER NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
);
'''

def seed_data(conn):
    # Admin user
    conn.execute("INSERT OR IGNORE INTO users (name, email, password_hash, phone, address, latitude, longitude, role) VALUES (?,?,?,?,?,?,?,?)",
        ('Admin User', 'admin@foodie.com', generate_password_hash('admin123'), '9999999999', 'Banjara Hills, Hyderabad', 17.4126, 78.4538, 'admin'))
    conn.execute("INSERT OR IGNORE INTO users (name, email, password_hash, phone, address, latitude, longitude, role) VALUES (?,?,?,?,?,?,?,?)",
        ('Test Customer', 'customer@foodie.com', generate_password_hash('customer123'), '8888888888', 'Madhapur, Hyderabad', 17.4486, 78.3908, 'customer'))

    # Restaurants
    restaurants = [
        (1, 'Spice Garden', 'Authentic Hyderabadi cuisine with rich flavors and aromatic spices.', 'Indian', 'Road No. 12, Banjara Hills', 'Hyderabad', 17.4126, 78.4538, '040-23456789', '/static/images/rest1.jpg', 4.5, 30, 150.0, 25.0, 1),
        (2, 'Dragon Palace', 'Best Chinese and Asian fusion food in the city.', 'Chinese', 'Madhapur Main Road', 'Hyderabad', 17.4486, 78.3908, '040-34567890', '/static/images/rest2.jpg', 4.2, 40, 200.0, 30.0, 1),
        (3, 'Pizza Mia', 'Wood-fired Italian pizzas and pastas with fresh ingredients.', 'Italian', 'Jubilee Hills Check Post', 'Hyderabad', 17.4325, 78.4071, '040-45678901', '/static/images/rest3.jpg', 4.7, 35, 250.0, 20.0, 1),
        (4, 'Burger Barn', 'Gourmet burgers, crispy fries and thick milkshakes.', 'American', 'Hitech City Main Road', 'Hyderabad', 17.4474, 78.3762, '040-56789012', '/static/images/rest4.jpg', 4.3, 25, 120.0, 15.0, 1),
        (5, 'Tandoor House', 'Classic North Indian curries, tandoor breads and kebabs.', 'North Indian', 'Somajiguda Circle', 'Hyderabad', 17.4239, 78.4562, '040-67890123', '/static/images/rest5.jpg', 4.6, 45, 180.0, 20.0, 1),
    ]
    for r in restaurants:
        conn.execute("INSERT OR IGNORE INTO restaurants (id,name,description,cuisine_type,address,city,latitude,longitude,phone,image_url,rating,delivery_time,min_order,delivery_fee,is_open) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", r)

    # Categories and menu items
    categories = [
        # Spice Garden (1)
        (1, 1, 'Biryani Specials', 1), (2, 1, 'Starters', 2), (3, 1, 'Main Course', 3), (4, 1, 'Desserts', 4),
        # Dragon Palace (2)
        (5, 2, 'Soups', 1), (6, 2, 'Noodles & Rice', 2), (7, 2, 'Mains', 3),
        # Pizza Mia (3)
        (8, 3, 'Pizzas', 1), (9, 3, 'Pastas', 2), (10, 3, 'Sides', 3),
        # Burger Barn (4)
        (11, 4, 'Burgers', 1), (12, 4, 'Sides & Fries', 2), (13, 4, 'Shakes', 3),
        # Tandoor House (5)
        (14, 5, 'Breads & Tandoor', 1), (15, 5, 'Curries', 2), (16, 5, 'Rice', 3),
    ]
    for c in categories:
        conn.execute("INSERT OR IGNORE INTO categories (id,restaurant_id,name,sort_order) VALUES (?,?,?,?)", c)

    menu_items = [
        # Spice Garden
        (1, 1, 1, 'Hyderabadi Chicken Biryani', 'Slow-cooked Dum biryani with aged Basmati rice', 320.0, '/static/images/food1.jpg', 0, 1),
        (2, 1, 1, 'Vegetable Biryani', 'Aromatic veg biryani with saffron and whole spices', 220.0, '/static/images/food2.jpg', 1, 1),
        (3, 2, 1, 'Chicken 65', 'Spicy crispy chicken with curry leaves', 220.0, '/static/images/food3.jpg', 0, 1),
        (4, 2, 1, 'Paneer Tikka', 'Grilled cottage cheese with mint chutney', 200.0, '/static/images/food4.jpg', 1, 1),
        (5, 3, 1, 'Butter Chicken', 'Creamy tomato-based chicken curry', 280.0, '/static/images/food5.jpg', 0, 1),
        (6, 3, 1, 'Dal Makhani', 'Slow-cooked black lentils in butter and cream', 180.0, '/static/images/food6.jpg', 1, 1),
        (7, 4, 1, 'Gulab Jamun', 'Soft milk solid dumplings in sugar syrup', 80.0, '/static/images/food7.jpg', 1, 1),
        # Dragon Palace
        (8, 5, 2, 'Hot & Sour Soup', 'Classic Chinese soup with vegetables and spices', 120.0, '/static/images/food8.jpg', 1, 1),
        (9, 5, 2, 'Chicken Sweet Corn Soup', 'Creamy corn soup with shredded chicken', 130.0, '/static/images/food9.jpg', 0, 1),
        (10, 6, 2, 'Hakka Noodles', 'Stir-fried noodles with veggies in soy sauce', 160.0, '/static/images/food10.jpg', 1, 1),
        (11, 6, 2, 'Chicken Fried Rice', 'Wok-tossed rice with egg and chicken', 180.0, '/static/images/food11.jpg', 0, 1),
        (12, 7, 2, 'Manchurian Dry', 'Crispy balls in spicy Manchurian sauce', 170.0, '/static/images/food12.jpg', 1, 1),
        # Pizza Mia
        (13, 8, 3, 'Margherita Pizza', 'Fresh tomato sauce, mozzarella, basil — classic!', 280.0, '/static/images/food13.jpg', 1, 1),
        (14, 8, 3, 'BBQ Chicken Pizza', 'Smoky BBQ sauce, grilled chicken, red onion', 350.0, '/static/images/food14.jpg', 0, 1),
        (15, 9, 3, 'Penne Arrabbiata', 'Penne pasta in spicy tomato sauce', 240.0, '/static/images/food15.jpg', 1, 1),
        (16, 9, 3, 'Spaghetti Carbonara', 'Creamy egg, bacon and parmesan pasta', 290.0, '/static/images/food16.jpg', 0, 1),
        (17, 10, 3, 'Garlic Bread', 'Toasted sourdough with garlic herb butter', 120.0, '/static/images/food17.jpg', 1, 1),
        # Burger Barn
        (18, 11, 4, 'Classic Cheeseburger', 'Beef patty, cheddar, lettuce, tomato, pickles', 220.0, '/static/images/food18.jpg', 0, 1),
        (19, 11, 4, 'Crispy Chicken Burger', 'Fried chicken fillet with coleslaw and sauce', 200.0, '/static/images/food19.jpg', 0, 1),
        (20, 11, 4, 'Veg Aloo Tikki Burger', 'Spiced potato patty with tangy chutneys', 150.0, '/static/images/food20.jpg', 1, 1),
        (21, 12, 4, 'Loaded Fries', 'Crispy fries topped with cheese and jalapenos', 130.0, '/static/images/food21.jpg', 1, 1),
        (22, 13, 4, 'Chocolate Milkshake', 'Thick blended chocolate shake with whipped cream', 120.0, '/static/images/food22.jpg', 1, 1),
        # Tandoor House
        (23, 14, 5, 'Butter Naan', 'Soft leavened bread baked in tandoor', 40.0, '/static/images/food23.jpg', 1, 1),
        (24, 14, 5, 'Tandoori Roti', 'Whole wheat bread from clay oven', 30.0, '/static/images/food24.jpg', 1, 1),
        (25, 14, 5, 'Seekh Kebab', 'Minced lamb kebabs grilled in tandoor', 260.0, '/static/images/food25.jpg', 0, 1),
        (26, 15, 5, 'Paneer Butter Masala', 'Cottage cheese in rich buttery gravy', 250.0, '/static/images/food26.jpg', 1, 1),
        (27, 15, 5, 'Mutton Rogan Josh', 'Slow-braised lamb in Kashmiri spices', 340.0, '/static/images/food27.jpg', 0, 1),
        (28, 16, 5, 'Jeera Rice', 'Cumin-tempered basmati rice', 120.0, '/static/images/food28.jpg', 1, 1),
    ]
    for m in menu_items:
        conn.execute("INSERT OR IGNORE INTO menu_items (id,category_id,restaurant_id,name,description,price,image_url,is_veg,is_available) VALUES (?,?,?,?,?,?,?,?,?)", m)

    conn.commit()
    print('Database seeded successfully!')

if __name__ == '__main__':
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print('Old database removed.')
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    seed_data(conn)
    conn.close()
    print(f'Database created at: {DB_PATH}')
    print('Demo accounts:')
    print('  Admin:    admin@foodie.com / admin123')
    print('  Customer: customer@foodie.com / customer123')
