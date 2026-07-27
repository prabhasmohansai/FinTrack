from datetime import datetime
from models import db

class SavingsGoal(db.Model):
    """SavingsGoal model to represent financial milestones."""
    __tablename__ = 'savings_goals'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    goal_name = db.Column(db.String(100), nullable=False) # e.g., New Car, Emergency Fund
    target_amount = db.Column(db.Numeric(10, 2), nullable=False)
    current_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    target_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<SavingsGoal {self.goal_name} - ${self.current_amount}/${self.target_amount}>"
