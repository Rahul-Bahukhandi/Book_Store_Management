from database import connect_db

def _fetch(sql, params=(), one=False):
    conn = connect_db()
    if conn is None: raise RuntimeError("Database connection failed")
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchone() if one else cur.fetchall()
    finally: conn.close()

def dashboard_sale_count():
    row = _fetch("SELECT COUNT(*) FROM sales;", one=True)
    return row[0]

def recent_sales(limit=5):
    return _fetch("""SELECT s.sale_id,c.name,s.sale_date,s.total_amount
                     FROM sales s JOIN customers c ON c.customer_id=s.customer_id
                     ORDER BY s.sale_date DESC,s.sale_id DESC LIMIT %s;""", (limit,))

def list_sales(search="", start_date="", end_date=""):
    sql = """SELECT s.sale_id,c.name,s.sale_date,s.total_amount
             FROM sales s JOIN customers c ON c.customer_id=s.customer_id"""
    conditions, params = [], []
    if search:
        conditions.append("(s.sale_id::text ILIKE %s OR c.name ILIKE %s)")
        params.extend([f"%{search}%",f"%{search}%"])
    if start_date:
        conditions.append("s.sale_date::date >= %s")
        params.append(start_date)
    if end_date:
        conditions.append("s.sale_date::date <= %s")
        params.append(end_date)
    if conditions: sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY s.sale_id DESC;"
    return _fetch(sql, tuple(params))

def get_sale(sale_id):
    return _fetch("""SELECT s.sale_id,s.sale_date,s.total_amount,c.name,c.email,c.phone
                     FROM sales s JOIN customers c ON c.customer_id=s.customer_id
                     WHERE s.sale_id=%s;""", (sale_id,), one=True)

def create_sale(conn, customer_id, book_ids, quantities):
    from decimal import Decimal
    if not book_ids or len(book_ids) != len(quantities):
        raise ValueError("Please select at least one book and quantity!")
    selected = {}
    for bid, qty in zip(book_ids, quantities):
        bid, qty = int(bid), int(qty)
        if qty <= 0: raise ValueError("Quantity must be greater than zero!")
        selected[bid] = selected.get(bid, 0) + qty
    with conn.cursor() as cur:
        cur.execute("SELECT customer_id FROM customers WHERE customer_id=%s;", (customer_id,))
        if cur.fetchone() is None: raise ValueError("Customer Not Found!")
        total, items = Decimal("0.00"), []
        for bid, qty in sorted(selected.items()):
            cur.execute("SELECT title,price,stock FROM books WHERE book_id=%s FOR UPDATE;", (bid,))
            book = cur.fetchone()
            if book is None: raise ValueError(f"Book ID {bid} not found!")
            title, price, stock = book
            if qty > stock:
                raise ValueError(f"Insufficient stock for {title}. Available stock: {stock}")
            total += price * qty
            items.append((bid,qty,price))
        cur.execute("""INSERT INTO sales (customer_id,total_amount)
                       VALUES (%s,%s) RETURNING sale_id;""", (customer_id,total))
        sale_id = cur.fetchone()[0]
        for bid, qty, price in items:
            cur.execute("""INSERT INTO sale_items (sale_id,book_id,quantity,price)
                           VALUES (%s,%s,%s,%s);""", (sale_id,bid,qty,price))
            cur.execute("UPDATE books SET stock=stock-%s WHERE book_id=%s;", (qty,bid))
    return sale_id
