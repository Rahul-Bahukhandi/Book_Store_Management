from database import connect_db

def get_sale_items(sale_id):
    conn = connect_db()
    if conn is None: raise RuntimeError("Database connection failed")
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT b.title,b.author,si.quantity,si.price,
                                  (si.quantity*si.price) AS subtotal
                           FROM sale_items si JOIN books b ON b.book_id=si.book_id
                           WHERE si.sale_id=%s;""", (sale_id,))
            return cur.fetchall()
    finally: conn.close()
