from datetime import datetime
from models import db

class Income(db.Model):
    """Income model to track user earnings."""
    __tablename__ = 'incomes'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    source = db.Column(db.String(100), nullable=False) # e.g., Salary, Freelance, Dividend
    category = db.Column(db.String(50), nullable=True) # Optional secondary grouping
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    description = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Income {self.source} - ${self.amount}>"
