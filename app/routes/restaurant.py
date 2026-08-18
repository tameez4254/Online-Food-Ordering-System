from flask import Blueprint, render_template, abort
from ..helpers import query_db

restaurant_bp = Blueprint('restaurant', __name__, url_prefix='/restaurant')

@restaurant_bp.route('/<int:restaurant_id>')
def detail(restaurant_id):
    restaurant = query_db('SELECT * FROM restaurants WHERE id = ?', [restaurant_id], one=True)
    if not restaurant:
        abort(404)
    categories = query_db(
        'SELECT * FROM categories WHERE restaurant_id = ? ORDER BY sort_order', [restaurant_id]
    )
    menu_by_cat = []
    for cat in categories:
        items = query_db(
            'SELECT * FROM menu_items WHERE category_id = ? AND is_available = 1 ORDER BY name',
            [cat['id']]
        )
        menu_by_cat.append((dict(cat), [dict(i) for i in items]))
    return render_template('restaurant/detail.html',
        restaurant=dict(restaurant),
        menu_by_cat=menu_by_cat
    )
