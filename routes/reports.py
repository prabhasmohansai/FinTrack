from flask import Blueprint, render_template, redirect, url_for, flash, request, Response, send_file
from flask_login import login_required, current_user
from models import db
from models.income import Income
from models.expense import Expense
from utils.export import export_transactions_csv, export_transactions_pdf
from algorithms.sorting import merge_sort
from datetime import datetime, date
import calendar

reports = Blueprint('reports', __name__)

def get_report_data(user_id, month, year):
    """Helper to query and format transaction data for a given month/year."""
    # 1. Fetch incomes and expenses based on month selection
    if month == 0:  # Yearly scope
        incomes = Income.query.filter(
            Income.user_id == user_id,
            db.extract('year', Income.date) == year
        ).all()
        expenses = Expense.query.filter(
            Expense.user_id == user_id,
            db.extract('year', Expense.date) == year
        ).all()
        scope_title = f"Yearly Report - {year}"
    else:  # Monthly scope
        incomes = Income.query.filter(
            Income.user_id == user_id,
            db.extract('month', Income.date) == month,
            db.extract('year', Income.date) == year
        ).all()
        expenses = Expense.query.filter(
            Expense.user_id == user_id,
            db.extract('month', Expense.date) == month,
            db.extract('year', Expense.date) == year
        ).all()
        month_name = calendar.month_name[month]
        scope_title = f"Monthly Report - {month_name} {year}"

    # 2. Combine into standard dictionary format
    transactions = []
    for inc in incomes:
        transactions.append({
            'id': inc.id,
            'type': 'income',
            'amount': float(inc.amount),
            'source_or_category': inc.source,
            'category': inc.category,
            'date': inc.date,
            'description': inc.description or ''
        })
        
    for exp in expenses:
        transactions.append({
            'id': exp.id,
            'type': 'expense',
            'amount': float(exp.amount),
            'source_or_category': exp.category,
            'category': exp.category,
            'date': exp.date,
            'description': exp.description or ''
        })

    # Sort chronologically by date ascending using Merge Sort
    sorted_tx = merge_sort(transactions, key_func=lambda x: x['date'], reverse=False)
    
    return sorted_tx, scope_title

@reports.route('/reports', methods=['GET'])
@login_required
def index():
    """Display financial analytics reports."""
    today = datetime.utcnow()
    month = request.args.get('month', today.month, type=int)
    year = request.args.get('year', today.year, type=int)

    # Fetch sorted transactions list
    transactions, scope_title = get_report_data(current_user.id, month, year)

    # Compute metrics using Hash Maps (dictionaries)
    total_income = 0.0
    total_expense = 0.0
    category_expenses = {}
    category_incomes = {}

    for tx in transactions:
        amt = tx['amount']
        if tx['type'] == 'income':
            total_income += amt
            category_incomes[tx['source_or_category']] = category_incomes.get(tx['source_or_category'], 0.0) + amt
        else:
            total_expense += amt
            category_expenses[tx['source_or_category']] = category_expenses.get(tx['source_or_category'], 0.0) + amt

    net_savings = total_income - total_expense

    return render_template(
        'reports/index.html',
        transactions=transactions,
        scope_title=scope_title,
        total_income=total_income,
        total_expense=total_expense,
        net_savings=net_savings,
        category_expenses=category_expenses,
        category_incomes=category_incomes,
        month=month,
        year=year
    )

@reports.route('/reports/export', methods=['GET'])
@login_required
def export():
    """Export transactions to CSV or PDF format."""
    today = datetime.utcnow()
    month = request.args.get('month', today.month, type=int)
    year = request.args.get('year', today.year, type=int)
    export_format = request.args.get('format', 'csv').lower()

    # Get sorted transaction list
    transactions, scope_title = get_report_data(current_user.id, month, year)

    if export_format == 'pdf':
        pdf_bytes = export_transactions_pdf(transactions, current_user.username, scope_title)
        filename = f"report_{year}_{month if month > 0 else 'yearly'}.pdf"
        
        return Response(
            pdf_bytes,
            mimetype="application/pdf",
            headers={"Content-disposition": f"attachment; filename={filename}"}
        )
    else:  # Default to CSV
        csv_data = export_transactions_csv(transactions)
        filename = f"report_{year}_{month if month > 0 else 'yearly'}.csv"
        
        return Response(
            csv_data,
            mimetype="text/csv",
            headers={"Content-disposition": f"attachment; filename={filename}"}
        )
