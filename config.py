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

def _get_database_uri():
    """
    Determine the database URI in order of priority:
    1. DATABASE_URL env var (Supabase / PostgreSQL on Render) — persistent, preferred
    2. SQLite fallback for local development
    """
    db_url = os.getenv('DATABASE_URL', '')

    if db_url:
        # Supabase / Heroku return 'postgres://' but SQLAlchemy needs 'postgresql+pg8000://'
        if db_url.startswith('postgres://'):
            db_url = db_url.replace('postgres://', 'postgresql+pg8000://', 1)
        elif db_url.startswith('postgresql://'):
            db_url = db_url.replace('postgresql://', 'postgresql+pg8000://', 1)
        # Remove sslmode from URL (pg8000 handles SSL via connect_args)
        if '?sslmode' in db_url:
            db_url = db_url.split('?sslmode')[0]
        return db_url

    # Local SQLite fallback
    instance_dir = os.path.join(_BASE_DIR, 'instance')
    os.makedirs(instance_dir, exist_ok=True)
    db_path = os.path.join(instance_dir, 'expense_tracker.db')
    return f'sqlite:///{db_path}'


class Config:
    """Base config class."""
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev_key_12345!@#')

    # Database — PostgreSQL (Supabase) in production, SQLite locally
    SQLALCHEMY_DATABASE_URI = _get_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session & Cookie Configuration
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = bool(_IS_PRODUCTION)   # True on cloud HTTPS, False locally
    SESSION_COOKIE_SAMESITE = 'Lax'

    # Keep users logged in for 30 days when "Remember Me" is checked
    REMEMBER_COOKIE_DURATION = timedelta(days=30)
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SECURE = bool(_IS_PRODUCTION)
    REMEMBER_COOKIE_SAMESITE = 'Lax'
    REMEMBER_COOKIE_NAME = 'fintrack_remember'

    # Permanent session lifetime — 7 days even without Remember Me
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
