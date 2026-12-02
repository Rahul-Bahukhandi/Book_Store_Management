from flask import Blueprint, render_template, request, redirect, url_for
from utils.auth import login_required
from utils.toast import set_toast
from queries import book_queries as q

book_bp = Blueprint("books", __name__)

@book_bp.route("/books")
@login_required
def books():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    return render_template("books.html", books=q.list_books(search,category),
        search=search,categories=q.list_categories(),selected_category=category)

@book_bp.route("/books/add", methods=["POST"])
@login_required
def add_book():
    try:
        q.add_book(request.form["title"].strip(),request.form["author"].strip(),
                   request.form["price"],request.form["stock"],request.form["category"].strip())
        set_toast("Book added successfully!")
    except Exception:
        set_toast("Unable to add book. Please check the details.", "error")
    return redirect(url_for("books.books"))

@book_bp.route("/books/edit/<int:book_id>")
@login_required
def edit_book(book_id):
    book = q.get_book(book_id)
    if book is None: return "Book Not Found", 404
    return render_template("edit_book.html",book=book)

@book_bp.route("/books/update/<int:book_id>", methods=["POST"])
@login_required
def update_book(book_id):
    try:
        q.update_book(book_id,request.form["title"].strip(),request.form["author"].strip(),
                      request.form["price"],request.form["stock"],request.form["category"].strip())
        set_toast("Book updated successfully!")
    except Exception:
        set_toast("Unable to update book. Please check the details.", "error")
    return redirect(url_for("books.books"))

@book_bp.route("/books/delete/<int:book_id>", methods=["POST"])
@login_required
def delete_book(book_id):
    try:
        q.delete_book(book_id)
        set_toast("Book deleted successfully!")
    except Exception:
        set_toast("Unable to delete book. It may be referenced by sales or rentals.", "error")
    return redirect(url_for("books.books"))
