from flask_sqlalchemy import SQLAlchemy

# Initialize db instance here so models and app.py can import it without circularity
db = SQLAlchemy()

# Import all models to register them on the metadata
from models.user import User
from models.income import Income
from models.expense import Expense
from models.budget import Budget
from models.savings import SavingsGoal
from models.notification import Notification
