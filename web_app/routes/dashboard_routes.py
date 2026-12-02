from flask import Blueprint, render_template
from utils.auth import login_required
from queries.book_queries import list_books
from queries.customer_queries import list_customers
from queries.sale_queries import dashboard_sale_count, recent_sales

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/")
@login_required
def dashboard():
    return render_template("dashboard.html",
        total_books=len(list_books()),
        total_customers=len(list_customers()),
        total_sales=dashboard_sale_count(),
        recent_sales=recent_sales(5))
