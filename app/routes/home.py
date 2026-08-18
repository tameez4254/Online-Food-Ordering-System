from flask import Blueprint, render_template, request, jsonify
from ..helpers import query_db, haversine

home_bp = Blueprint('home', __name__)

CUISINES = ['All', 'Indian', 'Chinese', 'Italian', 'American', 'North Indian']

@home_bp.route('/')
def index():
    featured = query_db(
        'SELECT * FROM restaurants WHERE is_open = 1 ORDER BY rating DESC LIMIT 3'
    )
    return render_template('home/index.html', featured=featured, cuisines=CUISINES)

@home_bp.route('/restaurants')
def restaurants():
    cuisine = request.args.get('cuisine', 'All')
    search = request.args.get('q', '').strip()
    sort = request.args.get('sort', 'rating')
    user_lat = request.args.get('lat', type=float)
    user_lng = request.args.get('lng', type=float)

    sql = 'SELECT * FROM restaurants WHERE is_open = 1'
    params = []

    if cuisine and cuisine != 'All':
        sql += ' AND cuisine_type = ?'
        params.append(cuisine)
    if search:
        sql += ' AND (name LIKE ? OR cuisine_type LIKE ? OR city LIKE ?)'
        params += [f'%{search}%', f'%{search}%', f'%{search}%']

    rows = query_db(sql, params)
    restaurants_list = [dict(r) for r in rows]

    # Compute distance if location available
    if user_lat and user_lng:
        for r in restaurants_list:
            if r['latitude'] and r['longitude']:
                r['distance'] = round(haversine(user_lat, user_lng, r['latitude'], r['longitude']), 1)
            else:
                r['distance'] = None

    # Sorting
    if sort == 'rating':
        restaurants_list.sort(key=lambda x: x['rating'], reverse=True)
    elif sort == 'delivery_time':
        restaurants_list.sort(key=lambda x: x['delivery_time'])
    elif sort == 'distance' and user_lat:
        restaurants_list.sort(key=lambda x: (x.get('distance') or 9999))
    elif sort == 'min_order':
        restaurants_list.sort(key=lambda x: x['min_order'])

    return render_template('home/index.html',
        restaurants=restaurants_list,
        cuisines=CUISINES,
        active_cuisine=cuisine,
        search=search,
        sort=sort,
        user_lat=user_lat,
        user_lng=user_lng,
        show_list=True
    )
