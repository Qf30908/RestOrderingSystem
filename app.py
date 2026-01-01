from flask import Flask
from flask_login import LoginManager
import eventlet
eventlet.monkey_patch()

from config import Config
from db import db
from sio import socketio

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
socketio.init_app(app, cors_allowed_origins="*", async_mode='eventlet')

# Import models after db is initialized
from models.user import User
from models.menu import Table, Ingredient, MenuItem
from models.orders import Order, OrderItem, Receipt

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Register blueprints
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.waiter import waiter_bp
from routes.cashier import cashier_bp

app.register_blueprint(auth_bp, url_prefix='/')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(waiter_bp, url_prefix='/waiter')
app.register_blueprint(cashier_bp, url_prefix='/cashier')

# Initialize database
with app.app_context():
    db.create_all()
    from seed import seed_database
    seed_database()

if __name__ == '__main__':
    # Run on all interfaces for LAN access
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)

