from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db
from models.budget import Budget
from models.expense import Expense
from routes.forms import BudgetForm
from datetime import datetime

budget = Blueprint('budget', __name__)

@budget.route('/budget', methods=['GET'])
@login_required
def index():
    """Display all budgets set for the chosen month and year, alongside spending progress."""
    today = datetime.utcnow()
    month = request.args.get('month', today.month, type=int)
    year = request.args.get('year', today.year, type=int)

    # Fetch budgets for user
    budgets_list = Budget.query.filter_by(user_id=current_user.id, month=month, year=year).all()

    # Calculate actual spent for each budgeted category
    budget_details = []
    for b in budgets_list:
        expenses = Expense.query.filter(
            Expense.user_id == current_user.id,
            Expense.category == b.category,
            db.extract('month', Expense.date) == month,
            db.extract('year', Expense.date) == year
        ).all()
        
        total_spent = sum(exp.amount for exp in expenses)
        percentage = (total_spent / b.amount) * 100 if b.amount > 0 else 0
        
        budget_details.append({
            'id': b.id,
            'category': b.category,
            'limit': float(b.amount),
            'spent': float(total_spent),
            'remaining': float(b.amount - total_spent),
            'percentage': round(percentage, 2)
        })

    return render_template(
        'budget/index.html',
        budgets=budget_details,
        month=month,
        year=year
    )

@budget.route('/budget/add', methods=['GET', 'POST'])
@login_required
def add():
    """Create a new category budget."""
    form = BudgetForm()
    
    if request.method == 'GET':
        today = datetime.utcnow()
        form.month.data = today.month
        form.year.data = today.year

    if form.validate_on_submit():
        existing_budget = Budget.query.filter_by(
            user_id=current_user.id,
            category=form.category.data,
            month=form.month.data,
            year=form.year.data
        ).first()

        if existing_budget:
            flash(f"A budget for {form.category.data} already exists in {form.month.data}/{form.year.data}. Try editing it instead.", "danger")
            return redirect(url_for('budget.index', month=form.month.data, year=form.year.data))

        new_budget = Budget(
            user_id=current_user.id,
            category=form.category.data,
            amount=form.amount.data,
            month=form.month.data,
            year=form.year.data
        )
        db.session.add(new_budget)
        db.session.commit()

        flash("Budget created successfully!", "success")
        return redirect(url_for('budget.index', month=form.month.data, year=form.year.data))

    return render_template('budget/form.html', title='Add Budget', form=form)

@budget.route('/budget/edit/<int:budget_id>', methods=['GET', 'POST'])
@login_required
def edit(budget_id):
    """Edit an existing budget."""
    budget_item = Budget.query.filter_by(id=budget_id, user_id=current_user.id).first_or_404()
    form = BudgetForm(obj=budget_item)

    if form.validate_on_submit():
        if (budget_item.category != form.category.data or 
            budget_item.month != form.month.data or 
            budget_item.year != form.year.data):
            
            existing = Budget.query.filter(
                Budget.id != budget_id,
                Budget.user_id == current_user.id,
                Budget.category == form.category.data,
                Budget.month == form.month.data,
                Budget.year == form.year.data
            ).first()
            
            if existing:
                flash(f"A budget for {form.category.data} already exists in {form.month.data}/{form.year.data}.", "danger")
                return render_template('budget/form.html', title='Edit Budget', form=form, budget=budget_item)

        budget_item.category = form.category.data
        budget_item.amount = form.amount.data
        budget_item.month = form.month.data
        budget_item.year = form.year.data
        db.session.commit()

        flash("Budget updated successfully!", "success")
        return redirect(url_for('budget.index', month=budget_item.month, year=budget_item.year))

    return render_template('budget/form.html', title='Edit Budget', form=form, budget=budget_item)

@budget.route('/budget/delete/<int:budget_id>', methods=['POST'])
@login_required
def delete(budget_id):
    """Delete a budget limit."""
    budget_item = Budget.query.filter_by(id=budget_id, user_id=current_user.id).first_or_404()
    month = budget_item.month
    year = budget_item.year
    
    db.session.delete(budget_item)
    db.session.commit()

    flash("Budget deleted successfully!", "success")
    return redirect(url_for('budget.index', month=month, year=year))
