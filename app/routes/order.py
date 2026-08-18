from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from ..helpers import query_db, execute_db
from datetime import datetime

order_bp = Blueprint('order', __name__, url_prefix='/orders')

@order_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    items = query_db('''
        SELECT ci.id, ci.quantity, ci.restaurant_id,
               mi.name, mi.price, mi.image_url,
               r.name AS restaurant_name, r.delivery_fee, r.min_order
        FROM cart_items ci
        JOIN menu_items mi ON ci.menu_item_id = mi.id
        JOIN restaurants r ON ci.restaurant_id = r.id
        WHERE ci.user_id = ?
    ''', [current_user.id])

    if not items:
        flash('Your cart is empty.', 'warning')
        return redirect(url_for('cart.view_cart'))

    subtotal = sum(i['price'] * i['quantity'] for i in items)
    delivery_fee = items[0]['delivery_fee']
    total = subtotal + delivery_fee

    if request.method == 'POST':
        address = request.form.get('delivery_address', '').strip()
        payment = request.form.get('payment_method', 'cod')
        notes = request.form.get('notes', '').strip()

        if not address:
            flash('Please provide a delivery address.', 'danger')
            return render_template('order/checkout.html',
                items=items, subtotal=subtotal,
                delivery_fee=delivery_fee, total=total
            )

        restaurant_id = items[0]['restaurant_id']

        # Create order
        order_id = execute_db(
            'INSERT INTO orders (user_id, restaurant_id, total_amount, delivery_fee, delivery_address, status, payment_method, notes) VALUES (?,?,?,?,?,?,?,?)',
            [current_user.id, restaurant_id, total, delivery_fee, address, 'pending', payment, notes]
        )

        # Create order items
        for item in items:
            execute_db(
                'INSERT INTO order_items (order_id, menu_item_id, name, price, quantity) VALUES (?,?,?,?,?)',
                [order_id, None, item['name'], item['price'], item['quantity']]
            )

        # Clear cart
        execute_db('DELETE FROM cart_items WHERE user_id = ?', [current_user.id])

        flash(f'Order #{order_id} placed successfully! Estimated delivery: 30-45 mins.', 'success')
        return redirect(url_for('order.detail', order_id=order_id))

    return render_template('order/checkout.html',
        items=items, subtotal=subtotal,
        delivery_fee=delivery_fee, total=total
    )

@order_bp.route('/')
@login_required
def history():
    orders = query_db('''
        SELECT o.*, r.name AS restaurant_name, r.image_url AS restaurant_image
        FROM orders o
        JOIN restaurants r ON o.restaurant_id = r.id
        WHERE o.user_id = ?
        ORDER BY o.created_at DESC
    ''', [current_user.id])
    return render_template('order/history.html', orders=orders)

@order_bp.route('/<int:order_id>')
@login_required
def detail(order_id):
    order = query_db('''
        SELECT o.*, r.name AS restaurant_name, r.phone AS restaurant_phone
        FROM orders o
        JOIN restaurants r ON o.restaurant_id = r.id
        WHERE o.id = ? AND o.user_id = ?
    ''', [order_id, current_user.id], one=True)
    if not order:
        flash('Order not found.', 'danger')
        return redirect(url_for('order.history'))
    items = query_db('SELECT * FROM order_items WHERE order_id = ?', [order_id])
    STATUS_STEPS = ['pending', 'confirmed', 'preparing', 'out_for_delivery', 'delivered']
    status_index = STATUS_STEPS.index(order['status']) if order['status'] in STATUS_STEPS else 0
    return render_template('order/detail.html',
        order=order, items=items,
        STATUS_STEPS=STATUS_STEPS, status_index=status_index
    )

@order_bp.route('/<int:order_id>/cancel', methods=['POST'])
@login_required
def cancel(order_id):
    order = query_db('SELECT * FROM orders WHERE id = ? AND user_id = ?', [order_id, current_user.id], one=True)
    if not order:
        return jsonify({'success': False, 'message': 'Order not found'}), 404
    if order['status'] != 'pending':
        return jsonify({'success': False, 'message': 'Only pending orders can be cancelled'})
    execute_db("UPDATE orders SET status = 'cancelled', updated_at = ? WHERE id = ?",
        [datetime.now().isoformat(), order_id])
    return jsonify({'success': True})
