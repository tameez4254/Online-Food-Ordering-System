from flask import Flask
from flask_login import LoginManager
from .config import config
from .helpers import close_db, User, query_db
import os

login_manager = LoginManager()

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Flask-Login setup
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        with app.app_context():
            from .helpers import get_db
            row = query_db('SELECT * FROM users WHERE id = ?', [user_id], one=True)
            if row:
                return User(row)
        return None

    # Teardown DB connection
    app.teardown_appcontext(close_db)

    # Register blueprints
    from .routes.auth import auth_bp
    from .routes.home import home_bp
    from .routes.restaurant import restaurant_bp
    from .routes.cart import cart_bp
    from .routes.order import order_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(home_bp)
    app.register_blueprint(restaurant_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(order_bp)

    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        from flask import render_template
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        from flask import render_template
        return render_template('errors/500.html'), 500

    return app
