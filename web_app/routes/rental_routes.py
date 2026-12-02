from decimal import Decimal, InvalidOperation
from flask import Blueprint, render_template, request, redirect, url_for
from database import connect_db
from utils.auth import login_required
from utils.toast import set_toast
from queries.rental_queries import rental_customers, list_rentals, create_rental, return_rental, purchase_rental
from queries.book_queries import available_books

rental_bp=Blueprint("rentals",__name__)

@rental_bp.route("/rentals")
@login_required
def rentals():
    return render_template("rentals.html",customers=rental_customers(),
                           books=available_books(),rentals=list_rentals())

@rental_bp.route("/rentals/add",methods=["POST"])
@login_required
def add_rental():
    conn=connect_db()
    if conn is None:
        set_toast("Database connection failed.","error")
        return redirect(url_for("rentals.rentals"))
    try:
        customer_id=int(request.form.get("customer_id","0"))
        book_id=int(request.form.get("book_id","0"))
        days=int(request.form.get("rental_days","0"))
        daily_rent=Decimal(request.form.get("daily_rent","20"))
        if customer_id<=0 or book_id<=0: raise ValueError("Please select a valid customer and book!")
        if days<=0: raise ValueError("Rental duration must be at least 1 day!")
        if daily_rent<=0: raise ValueError("Daily rent must be greater than zero!")
        create_rental(conn,customer_id,book_id,days,daily_rent)
        conn.commit()
        set_toast("Book rental created successfully!")
    except (ValueError,TypeError,InvalidOperation,ArithmeticError) as exc:
        conn.rollback()
        set_toast(str(exc),"error")
    except Exception:
        conn.rollback()
        set_toast("Error in creating rental.","error")
    finally:
        conn.close()
    return redirect(url_for("rentals.rentals"))

@rental_bp.route("/rentals/return/<int:rental_id>",methods=["POST"])
@login_required
def return_rental_route(rental_id):
    conn=connect_db()
    if conn is None:
        set_toast("Database connection failed.","error")
        return redirect(url_for("rentals.rentals"))
    try:
        amount=return_rental(conn,rental_id)
        conn.commit()
        set_toast(f"Book returned successfully. Final rent: Rs. {amount}")
    except ValueError as exc:
        conn.rollback()
        set_toast(str(exc),"error")
    except Exception:
        conn.rollback()
        set_toast("Error in returning book.","error")
    finally:
        conn.close()
    return redirect(url_for("rentals.rentals"))

@rental_bp.route("/rentals/purchase/<int:rental_id>",methods=["POST"])
@login_required
def purchase_rental_route(rental_id):
    conn=connect_db()
    if conn is None:
        set_toast("Database connection failed.","error")
        return redirect(url_for("rentals.rentals"))
    try:
        total=purchase_rental(conn,rental_id)
        conn.commit()
        set_toast(f"Rental converted into sale successfully. Total payable: Rs. {total}")
    except ValueError as exc:
        conn.rollback()
        set_toast(str(exc),"error")
    except Exception:
        conn.rollback()
        set_toast("Error in purchasing rented book.","error")
    finally:
        conn.close()
    return redirect(url_for("rentals.rentals"))
