from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_required, current_user
from models import db
from models.income import Income
from routes.forms import IncomeForm
from datetime import datetime

# Import custom DSA algorithms
from algorithms.sorting import merge_sort
from algorithms.searching import binary_search_by_amount

income = Blueprint('income', __name__)

@income.route('/income', methods=['GET'])
@login_required
def index():
    """List income records with search and filter functionality."""
    # Retrieve query parameters
    search_query = request.args.get('search', '').strip()
    category_filter = request.args.get('category', '').strip()
    sort_by = request.args.get('sort_by', 'date_desc').strip()
    search_amount = request.args.get('search_amount', '').strip()

    # Base query for the current user
    query = Income.query.filter_by(user_id=current_user.id)

    # Filtering by category
    if category_filter and category_filter != 'All':
        query = query.filter_by(category=category_filter)

    # Search keyword in source or description
    if search_query:
        query = query.filter(
            (Income.source.ilike(f"%{search_query}%")) | 
            (Income.description.ilike(f"%{search_query}%"))
        )

    # Fetch all matching incomes
    incomes_list = query.all()

    # Convert to dict representation for algorithms
    incomes_data = []
    for inc in incomes_list:
        incomes_data.append({
            'id': inc.id,
            'amount': float(inc.amount),
            'source_or_category': inc.source,
            'date': inc.date,
            'description': inc.description,
            'category': inc.category,
            'obj': inc
        })

    # --- INTEGRATION: BINARY SEARCH ---
    # If the user searches for a specific numeric amount, we use Binary Search
    if search_amount:
        try:
            target = float(search_amount)
            # Binary search requires sorted array, so we first sort by amount ascending
            sorted_by_amt = merge_sort(incomes_data, key_func=lambda x: x['amount'], reverse=False)
            
            # Run binary search
            match_idx = binary_search_by_amount(sorted_by_amt, target)
            
            if match_idx != -1:
                incomes_data = [sorted_by_amt[match_idx]]
            else:
                incomes_data = []
                flash(f"No income record found matching amount: ₹{target:.2f}", "info")
        except ValueError:
            flash("Please enter a valid numeric amount to search.", "danger")

    # --- INTEGRATION: MERGE SORT ---
    # Sort remaining results using custom Merge Sort
    if sort_by == 'amount_asc':
        incomes_data = merge_sort(incomes_data, key_func=lambda x: x['amount'], reverse=False)
    elif sort_by == 'amount_desc':
        incomes_data = merge_sort(incomes_data, key_func=lambda x: x['amount'], reverse=True)
    elif sort_by == 'date_asc':
        incomes_data = merge_sort(incomes_data, key_func=lambda x: x['date'], reverse=False)
    else: # Default: date_desc
        incomes_data = merge_sort(incomes_data, key_func=lambda x: x['date'], reverse=True)

    # Extract database models back from data dictionary
    final_incomes = [item['obj'] for item in incomes_data]

    # Get distinct categories for the filter dropdown
    categories = db.session.query(Income.category).filter_by(user_id=current_user.id).distinct().all()
    categories = [cat[0] for cat in categories if cat[0]]

    return render_template(
        'income/list.html',
        incomes=final_incomes,
        categories=categories,
        search_query=search_query,
        search_amount=search_amount,
        selected_category=category_filter,
        sort_by=sort_by
    )

@income.route('/income/add', methods=['GET', 'POST'])
@login_required
def add():
    """Add a new income record."""
    form = IncomeForm()
    if request.method == 'GET':
        form.date.data = datetime.utcnow().date()

    if form.validate_on_submit():
        new_income = Income(
            user_id=current_user.id,
            amount=form.amount.data,
            source=form.source.data,
            category=form.category.data,
            date=form.date.data,
            description=form.description.data
        )
        db.session.add(new_income)
        db.session.commit()

        # Track this action in our undo stack (LIFO) and clear redo history
        if 'undo_stack' not in session:
            session['undo_stack'] = []
        
        session['undo_stack'].append({
            'action': 'delete',
            'type': 'income',
            'id': new_income.id,
            'amount': float(new_income.amount),
            'source': new_income.source,
            'timestamp': datetime.utcnow().isoformat()
        })
        session['redo_stack'] = []
        session.modified = True

        flash('Income added successfully!', 'success')
        return redirect(url_for('income.index'))

    return render_template('income/form.html', title='Add Income', form=form)

@income.route('/income/edit/<int:income_id>', methods=['GET', 'POST'])
@login_required
def edit(income_id):
    """Edit an existing income record."""
    income_item = Income.query.filter_by(id=income_id, user_id=current_user.id).first_or_404()
    form = IncomeForm(obj=income_item)

    if form.validate_on_submit():
        income_item.amount = form.amount.data
        income_item.source = form.source.data
        income_item.category = form.category.data
        income_item.date = form.date.data
        income_item.description = form.description.data
        
        db.session.commit()
        flash('Income updated successfully!', 'success')
        return redirect(url_for('income.index'))

    return render_template('income/form.html', title='Edit Income', form=form, income=income_item)

@income.route('/income/delete/<int:income_id>', methods=['POST'])
@login_required
def delete(income_id):
    """Delete an income record."""
    income_item = Income.query.filter_by(id=income_id, user_id=current_user.id).first_or_404()
    
    # Save a backup in session before deleting so it can be restored via Undo
    if 'undo_stack' not in session:
        session['undo_stack'] = []
        
    session['undo_stack'].append({
        'action': 'restore',
        'type': 'income',
        'data': {
            'amount': float(income_item.amount),
            'source': income_item.source,
            'category': income_item.category,
            'date': income_item.date.isoformat(),
            'description': income_item.description
        },
        'timestamp': datetime.utcnow().isoformat()
    })
    session['redo_stack'] = []
    session.modified = True

    db.session.delete(income_item)
    db.session.commit()
    
    flash('Income deleted successfully!', 'success')
    return redirect(url_for('income.index'))
