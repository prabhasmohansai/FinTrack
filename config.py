import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Resolve the project base directory (absolute path to this file's folder)
_BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Detect if running on any cloud production platform (Render, Vercel, Railway, Heroku)
_IS_PRODUCTION = any([
    os.getenv('VERCEL'),
    os.getenv('RENDER'),
    os.getenv('RAILWAY_ENVIRONMENT'),
    os.getenv('DYNO'),  # Heroku
])

class Config:
    """Base config class."""
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev_key_12345!@#')

    # Database Configuration
    MYSQL_USER = os.getenv('DB_USER', 'root')
    MYSQL_PASSWORD = os.getenv('DB_PASSWORD', '')
    MYSQL_HOST = os.getenv('DB_HOST', 'localhost')
    MYSQL_PORT = os.getenv('DB_PORT', '3306')
    MYSQL_DB = os.getenv('DB_NAME', 'expense_tracker')

    MYSQL_DATABASE_URI = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', MYSQL_DATABASE_URI)

    # SQLite fallback — /tmp on Vercel (read-only FS), absolute instance/ path everywhere else
    if os.getenv('USE_SQLITE', 'true').lower() == 'true':
        if os.getenv('VERCEL'):
            _db_path = '/tmp/expense_tracker.db'
        else:
            _instance_dir = os.path.join(_BASE_DIR, 'instance')
            os.makedirs(_instance_dir, exist_ok=True)
            _db_path = os.path.join(_instance_dir, 'expense_tracker.db')
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{_db_path}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session & Cookie Configuration
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = bool(_IS_PRODUCTION)   # True on cloud HTTPS, False locally
    SESSION_COOKIE_SAMESITE = 'Lax'                # Prevent CSRF while allowing normal navigation

    # Keep users logged in for 30 days when "Remember Me" is checked
    REMEMBER_COOKIE_DURATION = timedelta(days=30)
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SECURE = bool(_IS_PRODUCTION)
    REMEMBER_COOKIE_SAMESITE = 'Lax'
    REMEMBER_COOKIE_NAME = 'fintrack_remember'      # Named cookie so browser keeps it reliably

    # Permanent session lifetime — 7 days even without Remember Me
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
