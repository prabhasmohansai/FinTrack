from flask import Blueprint, render_template, redirect, url_for, flash, session, request
from flask_login import login_required, current_user
from models import db
from models.income import Income
from models.expense import Expense
from models.savings import SavingsGoal
from models.notification import Notification
from datetime import datetime

# Import custom DSA implementations
from algorithms.ds_stack import Stack
from algorithms.ds_queue import Queue
from algorithms.sorting import merge_sort

dashboard = Blueprint('dashboard', __name__)

@dashboard.route('/dashboard')
@login_required
def index():
    """Render the dashboard page with sorted transaction summaries and notifications."""
    # 1. Fetch data for current user
    incomes = Income.query.filter_by(user_id=current_user.id).all()
    expenses = Expense.query.filter_by(user_id=current_user.id).all()
    savings_goals = SavingsGoal.query.filter_by(user_id=current_user.id).all()
    
    # 2. Calculate summary statistics using dictionaries (Hash Maps)
    total_income = sum(inc.amount for inc in incomes)
    total_expense = sum(exp.amount for exp in expenses)
    net_savings = total_income - total_expense

    # 3. Categorized Expense Aggregation (using a Hash Map / Dictionary)
    category_summary = {}
    for exp in expenses:
        category_summary[exp.category] = category_summary.get(exp.category, 0.0) + float(exp.amount)

    # 4. Combine transactions (Incomes and Expenses)
    combined_transactions = []
    
    for inc in incomes:
        combined_transactions.append({
            'type': 'income',
            'id': inc.id,
            'source_or_category': inc.source,
            'amount': float(inc.amount),
            'date': inc.date,
            'description': inc.description or 'No description'
        })
        
    for exp in expenses:
        combined_transactions.append({
            'type': 'expense',
            'id': exp.id,
            'source_or_category': exp.category,
            'amount': float(exp.amount),
            'date': exp.date,
            'description': exp.description or 'No description'
        })

    # --- INTEGRATION: MERGE SORT ---
    # Sort combined transactions using our custom Merge Sort by date descending
    sorted_transactions = merge_sort(
        combined_transactions, 
        key_func=lambda x: x['date'], 
        reverse=True
    )
    recent_transactions = sorted_transactions[:5]

    # --- INTEGRATION: QUEUE ---
    # Load unread notifications from DB
    notifications_db = Notification.query.filter_by(user_id=current_user.id, is_read=False)\
                                         .order_by(Notification.created_at.asc()).all()
    
    notification_queue = Queue(notifications_db)
    active_notifications = notification_queue.to_list()

    return render_template(
        'dashboard.html',
        total_income=total_income,
        total_expense=total_expense,
        net_savings=net_savings,
        category_summary=category_summary,
        recent_transactions=recent_transactions,
        savings_goals=savings_goals,
        notifications=active_notifications
    )

@dashboard.route('/undo', methods=['POST', 'GET'])
@login_required
def undo_action():
    """
    Global Undo endpoint.
    
    Uses a custom LIFO Stack to pop the user's last action from session memory
    and reverse the database transaction. Now updates the Redo stack with recovery data.
    """
    session_stack = session.get('undo_stack', [])
    stack = Stack(session_stack)

    if stack.is_empty():
        flash("No actions to undo!", "info")
        return redirect(url_for('dashboard.index'))

    action_info = stack.pop()
    session['undo_stack'] = stack.to_list()
    session.modified = True

    action_type = action_info.get('action')
    item_type = action_info.get('type')
    
    # Initialize redo stack
    session_redo = session.get('redo_stack', [])
    redo_stack = Stack(session_redo)
    
    try:
        if action_type == 'delete':
            item_id = action_info.get('id')
            if item_type == 'income':
                item = Income.query.filter_by(id=item_id, user_id=current_user.id).first()
                if item:
                    # Backup to REDO: re-inserting this item
                    redo_stack.push({
                        'action': 'restore',
                        'type': 'income',
                        'data': {
                            'amount': float(item.amount),
                            'source': item.source,
                            'category': item.category,
                            'date': item.date.isoformat(),
                            'description': item.description
                        }
                    })
                    db.session.delete(item)
                    db.session.commit()
                    flash(f"Undo: Removed recently added Income of ₹{action_info.get('amount'):.2f} from {action_info.get('source')}.", "warning")
                else:
                    flash("Unable to undo: Record already deleted.", "warning")
            elif item_type == 'expense':
                item = Expense.query.filter_by(id=item_id, user_id=current_user.id).first()
                if item:
                    # Backup to REDO: re-inserting this item
                    redo_stack.push({
                        'action': 'restore',
                        'type': 'expense',
                        'data': {
                            'amount': float(item.amount),
                            'category': item.category,
                            'date': item.date.isoformat(),
                            'description': item.description
                        }
                    })
                    db.session.delete(item)
                    db.session.commit()
                    flash(f"Undo: Removed recently added Expense of ₹{action_info.get('amount'):.2f} from {action_info.get('category')}.", "warning")
                else:
                    flash("Unable to undo: Record already deleted.", "warning")
                    
        elif action_type == 'restore':
            data = action_info.get('data', {})
            date_obj = datetime.strptime(data['date'], '%Y-%m-%d').date() if isinstance(data['date'], str) else data['date']
            
            if item_type == 'income':
                restored_income = Income(
                    user_id=current_user.id,
                    amount=data['amount'],
                    source=data['source'],
                    category=data['category'],
                    date=date_obj,
                    description=data['description']
                )
                db.session.add(restored_income)
                db.session.commit()
                
                # Backup to REDO: deleting this restored item
                redo_stack.push({
                    'action': 'delete',
                    'type': 'income',
                    'id': restored_income.id,
                    'amount': float(restored_income.amount),
                    'source': restored_income.source
                })
                flash(f"Undo: Restored deleted Income of ₹{data['amount']:.2f} from {data['source']}.", "success")
                
            elif item_type == 'expense':
                restored_expense = Expense(
                    user_id=current_user.id,
                    amount=data['amount'],
                    category=data['category'],
                    date=date_obj,
                    description=data['description']
                )
                db.session.add(restored_expense)
                db.session.commit()
                
                # Backup to REDO: deleting this restored item
                redo_stack.push({
                    'action': 'delete',
                    'type': 'expense',
                    'id': restored_expense.id,
                    'amount': float(restored_expense.amount),
                    'category': restored_expense.category
                })
                flash(f"Undo: Restored deleted Expense of ₹{data['amount']:.2f} for {data['category']}.", "success")

        session['redo_stack'] = redo_stack.to_list()
        session.modified = True

    except Exception as e:
        db.session.rollback()
        flash(f"Error executing undo: {str(e)}", "danger")

    referrer = request.referrer
    if referrer and request.host in referrer:
        return redirect(referrer)
    return redirect(url_for('dashboard.index'))


@dashboard.route('/redo', methods=['POST', 'GET'])
@login_required
def redo_action():
    """
    Global Redo endpoint.
    
    Pops the user's last undone action from the redo stack and reapplies it.
    Updates the Undo stack with reverse operation info.
    """
    session_redo = session.get('redo_stack', [])
    redo_stack = Stack(session_redo)

    if redo_stack.is_empty():
        flash("No actions to redo!", "info")
        return redirect(url_for('dashboard.index'))

    action_info = redo_stack.pop()
    session['redo_stack'] = redo_stack.to_list()
    session.modified = True

    action_type = action_info.get('action')
    item_type = action_info.get('type')
    
    try:
        session_stack = session.get('undo_stack', [])
        undo_stack = Stack(session_stack)
        
        if action_type == 'delete':
            item_id = action_info.get('id')
            if item_type == 'income':
                item = Income.query.filter_by(id=item_id, user_id=current_user.id).first()
                if item:
                    # Backup to UNDO: restore it
                    undo_stack.push({
                        'action': 'restore',
                        'type': 'income',
                        'data': {
                            'amount': float(item.amount),
                            'source': item.source,
                            'category': item.category,
                            'date': item.date.isoformat(),
                            'description': item.description
                        }
                    })
                    db.session.delete(item)
                    db.session.commit()
                    flash(f"Redo: Removed Income of ₹{action_info.get('amount'):.2f}.", "warning")
            elif item_type == 'expense':
                item = Expense.query.filter_by(id=item_id, user_id=current_user.id).first()
                if item:
                    # Backup to UNDO: restore it
                    undo_stack.push({
                        'action': 'restore',
                        'type': 'expense',
                        'data': {
                            'amount': float(item.amount),
                            'category': item.category,
                            'date': item.date.isoformat(),
                            'description': item.description
                        }
                    })
                    db.session.delete(item)
                    db.session.commit()
                    flash(f"Redo: Removed Expense of ₹{action_info.get('amount'):.2f}.", "warning")
                    
        elif action_type == 'restore':
            data = action_info.get('data', {})
            date_obj = datetime.strptime(data['date'], '%Y-%m-%d').date() if isinstance(data['date'], str) else data['date']
            
            if item_type == 'income':
                restored_income = Income(
                    user_id=current_user.id,
                    amount=data['amount'],
                    source=data['source'],
                    category=data['category'],
                    date=date_obj,
                    description=data['description']
                )
                db.session.add(restored_income)
                db.session.commit()
                
                # Backup to UNDO: delete it
                undo_stack.push({
                    'action': 'delete',
                    'type': 'income',
                    'id': restored_income.id,
                    'amount': float(restored_income.amount),
                    'source': restored_income.source
                })
                flash(f"Redo: Restored deleted Income of ₹{data['amount']:.2f}.", "success")
                
            elif item_type == 'expense':
                restored_expense = Expense(
                    user_id=current_user.id,
                    amount=data['amount'],
                    category=data['category'],
                    date=date_obj,
                    description=data['description']
                )
                db.session.add(restored_expense)
                db.session.commit()
                
                # Backup to UNDO: delete it
                undo_stack.push({
                    'action': 'delete',
                    'type': 'expense',
                    'id': restored_expense.id,
                    'amount': float(restored_expense.amount),
                    'category': restored_expense.category
                })
                flash(f"Redo: Restored deleted Expense of ₹{data['amount']:.2f}.", "success")

        session['undo_stack'] = undo_stack.to_list()
        session.modified = True
        
    except Exception as e:
        db.session.rollback()
        flash(f"Error executing redo: {str(e)}", "danger")

    referrer = request.referrer
    if referrer and request.host in referrer:
        return redirect(referrer)
    return redirect(url_for('dashboard.index'))

@dashboard.route('/notifications/clear', methods=['POST'])
@login_required
def clear_notifications():
    """Clear all unread notifications by marking them as read."""
    unread_notifications = Notification.query.filter_by(user_id=current_user.id, is_read=False).all()
    for n in unread_notifications:
        n.is_read = True
    db.session.commit()
    flash("Notifications cleared.", "success")
    return redirect(url_for('dashboard.index'))
