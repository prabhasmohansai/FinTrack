import os
from flask import Flask, jsonify, redirect, url_for
from models import db
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, current_user
from flask_wtf.csrf import CSRFProtect
from config import Config

# Initialize extensions
bcrypt = Bcrypt()
login_manager = LoginManager()
csrf = CSRFProtect()

def create_app(config_class=Config):
    """Application factory pattern."""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions with app context
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Add SSL connect args for PostgreSQL / Supabase (pg8000 driver)
    if not app.config['SQLALCHEMY_DATABASE_URI'].startswith('sqlite'):
        import ssl
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
            'connect_args': {'ssl_context': ssl_context},
            'pool_pre_ping': True,   # Test connection before using from pool
            'pool_recycle': 300,     # Recycle connections every 5 minutes
        }
    
    # Setup login views
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    login_manager.session_protection = None  # Disable aggressive session invalidation
    
    # Register user loader
    @login_manager.user_loader
    def load_user(user_id):
        from models.user import User
        return User.query.get(int(user_id))
    
    # Create the instance folder path if it does not exist
    os.makedirs(app.instance_path, exist_ok=True)
    
    # Auto-create all tables on startup (works for both SQLite locally and PostgreSQL on Supabase)
    try:
        with app.app_context():
            db.create_all()
    except Exception as e:
        print(f"[WARNING] Could not create tables at startup: {e}")
        print("[INFO] Tables will be created on first request if DB becomes available.")

    
    # Register blueprints
    from routes.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint)
    
    from routes.dashboard import dashboard as dashboard_blueprint
    app.register_blueprint(dashboard_blueprint)
    
    from routes.income import income as income_blueprint
    app.register_blueprint(income_blueprint)
    
    from routes.expense import expense as expense_blueprint
    app.register_blueprint(expense_blueprint)
    
    from routes.budget import budget as budget_blueprint
    app.register_blueprint(budget_blueprint)
    
    from routes.savings import savings as savings_blueprint
    app.register_blueprint(savings_blueprint)
    
    from routes.reports import reports as reports_blueprint
    app.register_blueprint(reports_blueprint)

    # Inject global metrics for base template layout (sidebar/header)
    @app.context_processor
    def inject_global_metrics():
        if current_user.is_authenticated:
            try:
                from models.income import Income
                from models.expense import Expense
                from models.savings import SavingsGoal
                from models.notification import Notification
                from algorithms.ds_queue import Queue
                
                incomes = Income.query.filter_by(user_id=current_user.id).all()
                expenses = Expense.query.filter_by(user_id=current_user.id).all()
                savings_goals = SavingsGoal.query.filter_by(user_id=current_user.id).all()
                
                total_income = sum(inc.amount for inc in incomes)
                total_expense = sum(exp.amount for exp in expenses)
                total_saved = sum(float(g.current_amount) for g in savings_goals)
                # Net Balance = Income - Expenses - Money set aside in Savings Goals
                net_savings = total_income - total_expense - total_saved
                
                # Fetch unread notifications
                notifications_db = Notification.query.filter_by(user_id=current_user.id, is_read=False)\
                                                     .order_by(Notification.created_at.asc()).all()
                notification_queue = Queue(notifications_db)
                active_notifications = notification_queue.to_list()
                
                return {
                    'global_net_savings': net_savings,
                    'global_notifications': active_notifications,
                    'global_savings_goals': savings_goals
                }
            except Exception:
                return {
                    'global_net_savings': 0.0,
                    'global_notifications': [],
                    'global_savings_goals': []
                }
        return {
            'global_net_savings': 0.0,
            'global_notifications': [],
            'global_savings_goals': []
        }
    
    # Placeholder route
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard.index'))
        return redirect(url_for('auth.login'))
        
    return app

# Instantiate Flask application globally for production WSGI servers (Gunicorn/Render)
app = create_app()

if __name__ == '__main__':
    # Run in debug mode for local development
    app.run(debug=True)
