from flask import Blueprint, render_template, request, redirect, url_for
from database import connect_db
from utils.auth import login_required
from utils.toast import set_toast
from queries.customer_queries import list_customers
from queries.book_queries import available_books
from queries.sale_queries import list_sales, get_sale, create_sale
from queries.sale_item_queries import get_sale_items

sales_bp = Blueprint("sales", __name__)

@sales_bp.route("/sales")
@login_required
def sales():
    search=request.args.get("search","").strip()
    start_date=request.args.get("start_date","")
    end_date=request.args.get("end_date","")
    return render_template("sales.html",customers=list_customers(),books=available_books(),
        sales=list_sales(search,start_date,end_date),search=search,
        start_date=start_date,end_date=end_date)

@sales_bp.route("/sales/add",methods=["POST"])
@login_required
def add_sale():
    conn=connect_db()
    if conn is None:
        set_toast("Database connection failed.","error")
        return redirect(url_for("sales.sales"))
    try:
        create_sale(conn,int(request.form["customer_id"]),
                    request.form.getlist("book_id[]"),request.form.getlist("quantity[]"))
        conn.commit()
        set_toast("Sale created successfully!")
    except (ValueError,TypeError,ArithmeticError) as exc:
        conn.rollback()
        set_toast(str(exc),"error")
    except Exception:
        conn.rollback()
        set_toast("Unable to create sale. Please try again.","error")
    finally:
        conn.close()
    return redirect(url_for("sales.sales"))

@sales_bp.route("/sales/<int:sale_id>")
@login_required
def view_sale_details(sale_id):
    sale=get_sale(sale_id)
    if sale is None: return "Sale not found!",404
    return render_template("sale_details.html",sale=sale,sale_items=get_sale_items(sale_id))
