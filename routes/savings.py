from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db
from models.savings import SavingsGoal
from models.notification import Notification
from routes.forms import SavingsGoalForm, SavingsContributionForm
from datetime import datetime

savings = Blueprint('savings', __name__)

@savings.route('/savings', methods=['GET'])
@login_required
def index():
    """List savings goals and their current completion progress."""
    goals = SavingsGoal.query.filter_by(user_id=current_user.id).all()
    
    # Pre-calculate progress percentages for each goal
    goal_details = []
    contribution_form = SavingsContributionForm()

    for g in goals:
        percentage = (g.current_amount / g.target_amount) * 100 if g.target_amount > 0 else 0
        if percentage > 100:
            percentage = 100
            
        goal_details.append({
            'goal': g,
            'percentage': round(percentage, 2),
            'remaining': float(g.target_amount - g.current_amount) if g.target_amount > g.current_amount else 0.0
        })

    return render_template(
        'savings/index.html',
        goals=goal_details,
        form=contribution_form
    )

@savings.route('/savings/add', methods=['GET', 'POST'])
@login_required
def add():
    """Create a new savings goal."""
    form = SavingsGoalForm()
    
    if form.validate_on_submit():
        new_goal = SavingsGoal(
            user_id=current_user.id,
            goal_name=form.goal_name.data,
            target_amount=form.target_amount.data,
            current_amount=form.current_amount.data or 0.00,
            target_date=form.target_date.data
        )
        db.session.add(new_goal)
        db.session.commit()

        # Check if goal was already reached upon creation
        if new_goal.current_amount >= new_goal.target_amount:
            msg = f"Congratulations! You've achieved your savings goal: {new_goal.goal_name}!"
            notification = Notification(user_id=current_user.id, message=msg)
            db.session.add(notification)
            db.session.commit()
            flash(msg, 'success')
        else:
            flash("Savings goal created successfully!", "success")
            
        return redirect(url_for('savings.index'))

    return render_template('savings/form.html', title='Add Savings Goal', form=form)

@savings.route('/savings/edit/<int:goal_id>', methods=['GET', 'POST'])
@login_required
def edit(goal_id):
    """Edit an existing savings goal."""
    goal_item = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user.id).first_or_404()
    form = SavingsGoalForm(obj=goal_item)

    if form.validate_on_submit():
        was_reached = goal_item.current_amount >= goal_item.target_amount

        goal_item.goal_name = form.goal_name.data
        goal_item.target_amount = form.target_amount.data
        goal_item.target_date = form.target_date.data

        # Guard: never allow current_amount to be set lower than what's already saved
        # This prevents accidental zeroing of savings progress
        new_current = form.current_amount.data or 0
        if new_current >= goal_item.current_amount:
            goal_item.current_amount = new_current
        # If user left it as 0 or below existing, keep the existing value

        db.session.commit()

        # Check if newly modified target values trigger milestone alert
        is_reached = goal_item.current_amount >= goal_item.target_amount
        if not was_reached and is_reached:
            msg = f"Congratulations! You've achieved your savings goal: {goal_item.goal_name}!"
            notification = Notification(user_id=current_user.id, message=msg)
            db.session.add(notification)
            db.session.commit()
            flash(msg, 'success')
        else:
            flash("Savings goal updated successfully!", "success")

        return redirect(url_for('savings.index'))

    return render_template('savings/form.html', title='Edit Savings Goal', form=form, goal=goal_item)

@savings.route('/savings/contribute/<int:goal_id>', methods=['POST'])
@login_required
def contribute(goal_id):
    """Contribute money towards a savings goal."""
    goal_item = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user.id).first_or_404()
    form = SavingsContributionForm()

    if form.validate_on_submit():
        was_reached = goal_item.current_amount >= goal_item.target_amount
        contribution = form.amount.data
        
        goal_item.current_amount += contribution
        db.session.commit()

        flash(f"Successfully contributed ₹{contribution:.2f} to {goal_item.goal_name}!", "success")

        # Trigger notification if target is met
        is_reached = goal_item.current_amount >= goal_item.target_amount
        if not was_reached and is_reached:
            msg = f"Congratulations! You have officially achieved your savings goal: {goal_item.goal_name} (₹{goal_item.current_amount:.2f} / ₹{goal_item.target_amount:.2f})!"
            notification = Notification(user_id=current_user.id, message=msg)
            db.session.add(notification)
            db.session.commit()
            flash(msg, 'success')
            
    else:
        # Flash form errors if any
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"Error in contribution input: {error}", "danger")

    return redirect(url_for('savings.index'))

@savings.route('/savings/delete/<int:goal_id>', methods=['POST'])
@login_required
def delete(goal_id):
    """Delete a savings goal."""
    goal_item = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user.id).first_or_404()
    db.session.delete(goal_item)
    db.session.commit()

    flash("Savings goal deleted successfully!", "success")
    return redirect(url_for('savings.index'))
