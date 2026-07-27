from datetime import datetime
from models import db

class Budget(db.Model):
    """Budget model to define monthly spend limits per category."""
    __tablename__ = 'budgets'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    category = db.Column(db.String(50), nullable=False) # e.g., Food, Rent, Utilities
    amount = db.Column(db.Numeric(10, 2), nullable=False) # Maximum limit
    month = db.Column(db.Integer, nullable=False) # 1 - 12
    year = db.Column(db.Integer, nullable=False)  # e.g., 2026
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Budget {self.category} - ${self.amount} for {self.month}/{self.year}>"
