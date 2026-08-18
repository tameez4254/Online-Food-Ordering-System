from flask import Blueprint, render_template, request, jsonify, session
from flask_login import login_required, current_user
from ..helpers import query_db, execute_db

cart_bp = Blueprint('cart', __name__, url_prefix='/cart')

def get_cart_items(user_id):
    return query_db('''
        SELECT ci.id, ci.quantity, ci.restaurant_id,
               mi.name, mi.price, mi.image_url, mi.is_veg,
               r.name AS restaurant_name, r.delivery_fee, r.min_order
        FROM cart_items ci
        JOIN menu_items mi ON ci.menu_item_id = mi.id
        JOIN restaurants r ON ci.restaurant_id = r.id
        WHERE ci.user_id = ?
    ''', [user_id])

@cart_bp.route('/')
@login_required
def view_cart():
    items = get_cart_items(current_user.id)
    subtotal = sum(i['price'] * i['quantity'] for i in items)
    delivery_fee = items[0]['delivery_fee'] if items else 0
    total = subtotal + delivery_fee
    restaurant_name = items[0]['restaurant_name'] if items else None
    return render_template('cart/cart.html',
        items=items, subtotal=subtotal,
        delivery_fee=delivery_fee, total=total,
        restaurant_name=restaurant_name
    )

@cart_bp.route('/count')
@login_required
def cart_count():
    result = query_db(
        'SELECT SUM(quantity) as cnt FROM cart_items WHERE user_id = ?',
        [current_user.id], one=True
    )
    return jsonify({'count': int(result['cnt'] or 0)})

@cart_bp.route('/add', methods=['POST'])
@login_required
def add_to_cart():
    data = request.get_json()
    menu_item_id = data.get('menu_item_id')
    restaurant_id = data.get('restaurant_id')

    if not menu_item_id or not restaurant_id:
        return jsonify({'success': False, 'message': 'Invalid request'}), 400

    # Check if cart has items from another restaurant
    existing = query_db(
        'SELECT DISTINCT restaurant_id FROM cart_items WHERE user_id = ?',
        [current_user.id], one=True
    )
    if existing and existing['restaurant_id'] != restaurant_id:
        rest = query_db('SELECT name FROM restaurants WHERE id = ?', [existing['restaurant_id']], one=True)
        return jsonify({
            'success': False,
            'conflict': True,
            'message': f'Your cart has items from {rest["name"]}. Clear cart to add from this restaurant.'
        })

    # Check if item exists in cart
    item = query_db(
        'SELECT * FROM cart_items WHERE user_id = ? AND menu_item_id = ?',
        [current_user.id, menu_item_id], one=True
    )
    if item:
        execute_db(
            'UPDATE cart_items SET quantity = quantity + 1 WHERE id = ?', [item['id']]
        )
    else:
        execute_db(
            'INSERT INTO cart_items (user_id, menu_item_id, restaurant_id) VALUES (?,?,?)',
            [current_user.id, menu_item_id, restaurant_id]
        )

    result = query_db(
        'SELECT SUM(quantity) as cnt FROM cart_items WHERE user_id = ?',
        [current_user.id], one=True
    )
    return jsonify({'success': True, 'cart_count': int(result['cnt'] or 0)})

@cart_bp.route('/update', methods=['POST'])
@login_required
def update_cart():
    data = request.get_json()
    item_id = data.get('item_id')
    action = data.get('action')  # 'inc' or 'dec'

    item = query_db('SELECT * FROM cart_items WHERE id = ? AND user_id = ?', [item_id, current_user.id], one=True)
    if not item:
        return jsonify({'success': False, 'message': 'Item not found'}), 404

    if action == 'inc':
        execute_db('UPDATE cart_items SET quantity = quantity + 1 WHERE id = ?', [item_id])
    elif action == 'dec':
        if item['quantity'] <= 1:
            execute_db('DELETE FROM cart_items WHERE id = ?', [item_id])
        else:
            execute_db('UPDATE cart_items SET quantity = quantity - 1 WHERE id = ?', [item_id])

    items = get_cart_items(current_user.id)
    subtotal = sum(i['price'] * i['quantity'] for i in items)
    delivery_fee = items[0]['delivery_fee'] if items else 0
    cart_count_result = query_db('SELECT SUM(quantity) as cnt FROM cart_items WHERE user_id = ?', [current_user.id], one=True)
    return jsonify({
        'success': True,
        'subtotal': subtotal,
        'delivery_fee': delivery_fee,
        'total': subtotal + delivery_fee,
        'cart_count': int(cart_count_result['cnt'] or 0),
        'empty': len(items) == 0
    })

@cart_bp.route('/remove', methods=['POST'])
@login_required
def remove_item():
    data = request.get_json()
    item_id = data.get('item_id')
    execute_db('DELETE FROM cart_items WHERE id = ? AND user_id = ?', [item_id, current_user.id])
    items = get_cart_items(current_user.id)
    subtotal = sum(i['price'] * i['quantity'] for i in items)
    delivery_fee = items[0]['delivery_fee'] if items else 0
    cart_count_result = query_db('SELECT SUM(quantity) as cnt FROM cart_items WHERE user_id = ?', [current_user.id], one=True)
    return jsonify({
        'success': True,
        'subtotal': subtotal,
        'delivery_fee': delivery_fee,
        'total': subtotal + delivery_fee,
        'cart_count': int(cart_count_result['cnt'] or 0),
        'empty': len(items) == 0
    })

@cart_bp.route('/clear', methods=['POST'])
@login_required
def clear_cart():
    execute_db('DELETE FROM cart_items WHERE user_id = ?', [current_user.id])
    return jsonify({'success': True})
