from database import connect_db

def _fetch_all(sql, params=()):
    conn = connect_db()
    if conn is None: raise RuntimeError("Database connection failed")
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally: conn.close()

def _fetch_one(sql, params=()):
    conn = connect_db()
    if conn is None: raise RuntimeError("Database connection failed")
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchone()
    finally: conn.close()

def list_books(search="", category=""):
    sql = """SELECT book_id,title,author,price,stock,category FROM books
             WHERE (title ILIKE %s OR author ILIKE %s)"""
    params = [f"%{search}%", f"%{search}%"]
    if category:
        sql += " AND category=%s"
        params.append(category)
    sql += " ORDER BY book_id;"
    return _fetch_all(sql, tuple(params))

def list_categories():
    return _fetch_all("""SELECT DISTINCT category FROM books
                         WHERE category IS NOT NULL ORDER BY category;""")

def get_book(book_id):
    return _fetch_one("""SELECT book_id,title,author,price,stock,category
                         FROM books WHERE book_id=%s;""", (book_id,))

def add_book(title, author, price, stock, category):
    conn = connect_db()
    if conn is None: raise RuntimeError("Database connection failed")
    try:
        with conn.cursor() as cur:
            cur.execute("""INSERT INTO books (title,author,price,stock,category)
                           VALUES (%s,%s,%s,%s,%s);""",
                        (title,author,price,stock,category))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally: conn.close()

def update_book(book_id, title, author, price, stock, category):
    conn = connect_db()
    if conn is None: raise RuntimeError("Database connection failed")
    try:
        with conn.cursor() as cur:
            cur.execute("""UPDATE books SET title=%s,author=%s,price=%s,stock=%s,category=%s
                           WHERE book_id=%s;""",
                        (title,author,price,stock,category,book_id))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally: conn.close()

def delete_book(book_id):
    conn = connect_db()
    if conn is None: raise RuntimeError("Database connection failed")
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM books WHERE book_id=%s;", (book_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally: conn.close()

def available_books():
    return _fetch_all("""SELECT book_id,title,author,price,stock FROM books
                         WHERE stock>0 ORDER BY title;""")
