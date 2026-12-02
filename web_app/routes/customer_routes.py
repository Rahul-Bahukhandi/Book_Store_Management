from flask import Blueprint, render_template, request, redirect, url_for
from utils.auth import login_required
from utils.toast import set_toast
from queries import customer_queries as q

customer_bp = Blueprint("customers", __name__)

@customer_bp.route("/customers")
@login_required
def customers():
    search = request.args.get("search","").strip()
    return render_template("customers.html",customers=q.list_customers(search),search=search)

@customer_bp.route("/customers/add", methods=["POST"])
@login_required
def add_customer():
    name,email,phone = (request.form.get(k,"").strip() for k in ("name","email","phone"))
    if not phone.isdigit() or len(phone)!=10:
        set_toast("Phone number must be exactly 10 digits!","error")
    else:
        try:
            q.add_customer(name,email,phone)
            set_toast("Customer added successfully!")
        except Exception:
            set_toast("Unable to add customer. Please check the details.","error")
    return redirect(url_for("customers.customers"))

@customer_bp.route("/customers/edit/<int:customer_id>")
@login_required
def edit_customer(customer_id):
    customer=q.get_customer(customer_id)
    if customer is None: return "Customer Not Found",404
    return render_template("edit_customers.html",customer=customer)

@customer_bp.route("/customers/update/<int:customer_id>",methods=["POST"])
@login_required
def update_customer(customer_id):
    name,email,phone=(request.form.get(k,"").strip() for k in ("name","email","phone"))
    if not phone.isdigit() or len(phone)!=10:
        set_toast("Phone number must be exactly 10 digits!","error")
    else:
        try:
            q.update_customer(customer_id,name,email,phone)
            set_toast("Customer updated successfully!")
        except Exception:
            set_toast("Unable to update customer.","error")
    return redirect(url_for("customers.customers"))

@customer_bp.route("/customers/delete/<int:customer_id>",methods=["POST"])
@login_required
def delete_customer(customer_id):
    try:
        if q.customer_has_sales(customer_id):
            set_toast("Cannot delete customer because sales records exist!","error")
        else:
            q.delete_customer(customer_id)
            set_toast("Customer deleted successfully!")
    except Exception:
        set_toast("Unable to delete customer. Check related records.","error")
    return redirect(url_for("customers.customers"))
