import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Resolve the project base directory (absolute path to this file's folder)
_BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    """Base config class."""
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev_key_12345!@#')
    
    # Database Configuration
    # Default to local SQLite if MySQL credentials are not provided
    MYSQL_USER = os.getenv('DB_USER', 'root')
    MYSQL_PASSWORD = os.getenv('DB_PASSWORD', '')
    MYSQL_HOST = os.getenv('DB_HOST', 'localhost')
    MYSQL_PORT = os.getenv('DB_PORT', '3306')
    MYSQL_DB = os.getenv('DB_NAME', 'expense_tracker')
    
    # Try to construct MySQL connection string first, else fallback to SQLite
    MYSQL_DATABASE_URI = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', MYSQL_DATABASE_URI)
    
    # Fallback to SQLite by default if mysql is not explicitly selected/configured
    # Use /tmp on Vercel (read-only serverless filesystem), absolute instance/ path locally
    if os.getenv('USE_SQLITE', 'true').lower() == 'true':
        if os.getenv('VERCEL'):
            _db_path = '/tmp/expense_tracker.db'
        else:
            _instance_dir = os.path.join(_BASE_DIR, 'instance')
            os.makedirs(_instance_dir, exist_ok=True)  # Ensure folder exists
            _db_path = os.path.join(_instance_dir, 'expense_tracker.db')
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{_db_path}"
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session Configuration
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = os.getenv('VERCEL') is not None  # True on Vercel (HTTPS), False locally
