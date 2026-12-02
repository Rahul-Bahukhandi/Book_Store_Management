from database import connect_db

def _fetch(sql, params=()):
    conn = connect_db()
    if conn is None: raise RuntimeError("Database connection failed")
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally: conn.close()

def rental_customers():
    return _fetch("SELECT customer_id,name,phone FROM customers ORDER BY name;")

def list_rentals():
    return _fetch("""SELECT r.rental_id,c.name,c.phone,b.title,r.rental_date,r.due_date,
                            r.rental_days,r.daily_rent,
                            CASE WHEN r.status='active' AND CURRENT_DATE>r.due_date
                                 THEN 'overdue' ELSE r.status END AS display_status,
                            CASE WHEN r.status IN ('returned','purchased')
                                 THEN COALESCE(r.final_rent,0) ELSE NULL END AS current_rent,
                            b.price AS book_price,r.return_date,r.purchase_date
                     FROM book_rentals r
                     JOIN customers c ON c.customer_id=r.customer_id
                     JOIN books b ON b.book_id=r.book_id
                     ORDER BY CASE WHEN r.status='active' AND CURRENT_DATE>r.due_date THEN 0
                                   WHEN r.status='active' THEN 1 ELSE 2 END,
                              r.rental_id DESC;""")

def create_rental(conn, customer_id, book_id, rental_days, daily_rent):
    with conn.cursor() as cur:
        cur.execute("SELECT customer_id FROM customers WHERE customer_id=%s;", (customer_id,))
        if cur.fetchone() is None: raise ValueError("Customer not found!")
        cur.execute("SELECT title,stock FROM books WHERE book_id=%s FOR UPDATE;", (book_id,))
        book = cur.fetchone()
        if book is None: raise ValueError("Book not found!")
        if book[1] < 1: raise ValueError(f"{book[0]} is currently out of stock!")
        cur.execute("""INSERT INTO book_rentals
                       (customer_id,book_id,rental_date,rental_days,due_date,daily_rent)
                       VALUES (%s,%s,CURRENT_DATE,%s,CURRENT_DATE+%s,%s);""",
                    (customer_id,book_id,rental_days,rental_days,daily_rent))
        cur.execute("UPDATE books SET stock=stock-1 WHERE book_id=%s;", (book_id,))

def return_rental(conn, rental_id):
    with conn.cursor() as cur:
        cur.execute("""SELECT book_id,daily_rent,rental_date,status FROM book_rentals
                       WHERE rental_id=%s FOR UPDATE;""", (rental_id,))
        row = cur.fetchone()
        if row is None: raise ValueError("Rental record not found!")
        book_id,daily_rent,rental_date,status = row
        if status != "active": raise ValueError("This rental is already closed!")
        cur.execute("SELECT %s * GREATEST(CURRENT_DATE-%s,1);", (daily_rent,rental_date))
        final_rent = cur.fetchone()[0]
        cur.execute("""UPDATE book_rentals SET status='returned',return_date=CURRENT_DATE,
                       final_rent=%s WHERE rental_id=%s;""", (final_rent,rental_id))
        cur.execute("UPDATE books SET stock=stock+1 WHERE book_id=%s;", (book_id,))
        return final_rent

def purchase_rental(conn, rental_id):
    with conn.cursor() as cur:
        cur.execute("""SELECT r.customer_id,r.book_id,r.daily_rent,r.rental_date,r.status,b.price
                       FROM book_rentals r JOIN books b ON b.book_id=r.book_id
                       WHERE r.rental_id=%s FOR UPDATE OF r,b;""", (rental_id,))
        row = cur.fetchone()
        if row is None: raise ValueError("Rental record not found!")
        customer_id,book_id,daily_rent,rental_date,status,book_price = row
        if status != "active":
            raise ValueError("Only active rentals can be converted into a purchase!")
        cur.execute("SELECT %s * GREATEST(CURRENT_DATE-%s,0);", (daily_rent,rental_date))
        accumulated = cur.fetchone()[0]
        total = book_price + accumulated
        cur.execute("""INSERT INTO sales (customer_id,total_amount)
                       VALUES (%s,%s) RETURNING sale_id;""", (customer_id,total))
        sale_id = cur.fetchone()[0]
        cur.execute("""INSERT INTO sale_items (sale_id,book_id,quantity,price)
                       VALUES (%s,%s,1,%s);""", (sale_id,book_id,total))
        cur.execute("""UPDATE book_rentals SET status='purchased',purchase_date=CURRENT_DATE,
                       final_rent=%s WHERE rental_id=%s;""", (total,rental_id))
        return total
