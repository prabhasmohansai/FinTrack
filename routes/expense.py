from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_required, current_user
from models import db
from models.expense import Expense
from models.budget import Budget
from models.notification import Notification
from routes.forms import ExpenseForm
from datetime import datetime, date
from decimal import Decimal

# Import custom DSA algorithms
from algorithms.sorting import merge_sort
from algorithms.searching import binary_search_by_amount

expense = Blueprint('expense', __name__)

@expense.route('/expense', methods=['GET'])
@login_required
def index():
    """List expense records with search and filter functionality."""
    # Retrieve query parameters
    search_query = request.args.get('search', '').strip()
    category_filter = request.args.get('category', '').strip()
    sort_by = request.args.get('sort_by', 'date_desc').strip()
    search_amount = request.args.get('search_amount', '').strip()

    # Base query for current user
    query = Expense.query.filter_by(user_id=current_user.id)

    # Filter by category
    if category_filter and category_filter != 'All':
        query = query.filter_by(category=category_filter)

    # Search keyword in description
    if search_query:
        query = query.filter(Expense.description.ilike(f"%{search_query}%"))

    expenses_list = query.all()

    # Convert to dict representation for algorithms
    expenses_data = []
    for exp in expenses_list:
        expenses_data.append({
            'id': exp.id,
            'amount': float(exp.amount),
            'source_or_category': exp.category,
            'date': exp.date,
            'description': exp.description,
            'obj': exp
        })

    # --- INTEGRATION: BINARY SEARCH ---
    # If the user searches for a specific numeric amount, we use Binary Search
    if search_amount:
        try:
            target = float(search_amount)
            # Binary search requires sorted array, so we first sort by amount ascending
            sorted_by_amt = merge_sort(expenses_data, key_func=lambda x: x['amount'], reverse=False)
            
            # Run binary search
            match_idx = binary_search_by_amount(sorted_by_amt, target)
            
            if match_idx != -1:
                expenses_data = [sorted_by_amt[match_idx]]
            else:
                expenses_data = []
                flash(f"No expense record found matching amount: ₹{target:.2f}", "info")
        except ValueError:
            flash("Please enter a valid numeric amount to search.", "danger")

    # --- INTEGRATION: MERGE SORT ---
    # Sort remaining results using custom Merge Sort
    if sort_by == 'amount_asc':
        expenses_data = merge_sort(expenses_data, key_func=lambda x: x['amount'], reverse=False)
    elif sort_by == 'amount_desc':
        expenses_data = merge_sort(expenses_data, key_func=lambda x: x['amount'], reverse=True)
    elif sort_by == 'date_asc':
        expenses_data = merge_sort(expenses_data, key_func=lambda x: x['date'], reverse=False)
    else: # Default: date_desc
        expenses_data = merge_sort(expenses_data, key_func=lambda x: x['date'], reverse=True)

    # Extract database models back from data dictionary
    final_expenses = [item['obj'] for item in expenses_data]

    # Get distinct categories for filter dropdown
    categories = db.session.query(Expense.category).filter_by(user_id=current_user.id).distinct().all()
    categories = [cat[0] for cat in categories if cat[0]]

    return render_template(
        'expense/list.html',
        expenses=final_expenses,
        categories=categories,
        search_query=search_query,
        search_amount=search_amount,
        selected_category=category_filter,
        sort_by=sort_by
    )

@expense.route('/expense/add', methods=['GET', 'POST'])
@login_required
def add():
    """Add a new expense and check against monthly budget ceilings."""
    form = ExpenseForm()
    if request.method == 'GET':
        form.date.data = datetime.utcnow().date()

    if form.validate_on_submit():
        new_expense = Expense(
            user_id=current_user.id,
            amount=form.amount.data,
            category=form.category.data,
            date=form.date.data,
            description=form.description.data
        )
        db.session.add(new_expense)
        db.session.commit()

        # --- BUDGET CHECK ALGORITHM ---
        exp_date = form.date.data
        budget = Budget.query.filter_by(
            user_id=current_user.id, 
            category=form.category.data,
            month=exp_date.month,
            year=exp_date.year
        ).first()

        if budget:
            monthly_expenses = Expense.query.filter(
                Expense.user_id == current_user.id,
                Expense.category == form.category.data,
                db.extract('month', Expense.date) == exp_date.month,
                db.extract('year', Expense.date) == exp_date.year
            ).all()
            
            total_spent = sum(exp.amount for exp in monthly_expenses)
            
            if total_spent > budget.amount:
                excess_amount = total_spent - budget.amount
                alert_msg = f"Alert: You have exceeded your monthly budget of ₹{budget.amount:.2f} for {form.category.data} by ₹{excess_amount:.2f}!"
                
                notification = Notification(user_id=current_user.id, message=alert_msg)
                db.session.add(notification)
                db.session.commit()
                
                flash(alert_msg, 'warning')
            elif total_spent >= budget.amount * Decimal('0.9'):
                alert_msg = f"Warning: You have reached 90% of your monthly budget for {form.category.data} (₹{total_spent:.2f} / ₹{budget.amount:.2f})."
                notification = Notification(user_id=current_user.id, message=alert_msg)
                db.session.add(notification)
                db.session.commit()
                
                flash(alert_msg, 'warning')

        # --- UNDO TRACKING ---
        if 'undo_stack' not in session:
            session['undo_stack'] = []
            
        session['undo_stack'].append({
            'action': 'delete',
            'type': 'expense',
            'id': new_expense.id,
            'amount': float(new_expense.amount),
            'category': new_expense.category,
            'timestamp': datetime.utcnow().isoformat()
        })
        session['redo_stack'] = []
        session.modified = True

        flash('Expense added successfully!', 'success')
        return redirect(url_for('expense.index'))

    return render_template('expense/form.html', title='Add Expense', form=form)

@expense.route('/expense/edit/<int:expense_id>', methods=['GET', 'POST'])
@login_required
def edit(expense_id):
    """Edit an existing expense record."""
    expense_item = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    form = ExpenseForm(obj=expense_item)

    if form.validate_on_submit():
        expense_item.amount = form.amount.data
        expense_item.category = form.category.data
        expense_item.date = form.date.data
        expense_item.description = form.description.data
        db.session.commit()
        
        # Check budget again
        exp_date = form.date.data
        budget = Budget.query.filter_by(
            user_id=current_user.id,
            category=form.category.data,
            month=exp_date.month,
            year=exp_date.year
        ).first()
        
        if budget:
            monthly_expenses = Expense.query.filter(
                Expense.user_id == current_user.id,
                Expense.category == form.category.data,
                db.extract('month', Expense.date) == exp_date.month,
                db.extract('year', Expense.date) == exp_date.year
            ).all()
            total_spent = sum(exp.amount for exp in monthly_expenses)
            
            if total_spent > budget.amount:
                alert_msg = f"Alert: Editing this expense caused you to exceed your budget for {form.category.data} (₹{total_spent:.2f} / ₹{budget.amount:.2f})!"
                notification = Notification(user_id=current_user.id, message=alert_msg)
                db.session.add(notification)
                db.session.commit()
                flash(alert_msg, 'warning')

        flash('Expense updated successfully!', 'success')
        return redirect(url_for('expense.index'))

    return render_template('expense/form.html', title='Edit Expense', form=form, expense=expense_item)

@expense.route('/expense/delete/<int:expense_id>', methods=['POST'])
@login_required
def delete(expense_id):
    """Delete an expense record."""
    expense_item = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    
    # Save recovery state for Undo
    if 'undo_stack' not in session:
        session['undo_stack'] = []
        
    session['undo_stack'].append({
        'action': 'restore',
        'type': 'expense',
        'data': {
            'amount': float(expense_item.amount),
            'category': expense_item.category,
            'date': expense_item.date.isoformat(),
            'description': expense_item.description
        },
        'timestamp': datetime.utcnow().isoformat()
    })
    session['redo_stack'] = []
    session.modified = True

    db.session.delete(expense_item)
    db.session.commit()
    
    flash('Expense deleted successfully!', 'success')
    return redirect(url_for('expense.index'))
