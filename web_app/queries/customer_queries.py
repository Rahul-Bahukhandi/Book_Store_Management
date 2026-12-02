from database import connect_db

def _run_fetch(sql, params=(), one=False):
    conn = connect_db()
    if conn is None: raise RuntimeError("Database connection failed")
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchone() if one else cur.fetchall()
    finally: conn.close()

def list_customers(search=""):
    value = f"%{search}%"
    return _run_fetch("""SELECT customer_id,name,email,phone FROM customers
                         WHERE name ILIKE %s OR phone ILIKE %s
                         ORDER BY customer_id;""", (value,value))

def get_customer(customer_id):
    return _run_fetch("""SELECT customer_id,name,email,phone FROM customers
                         WHERE customer_id=%s;""", (customer_id,), one=True)

def add_customer(name,email,phone):
    _write("INSERT INTO customers (name,email,phone) VALUES (%s,%s,%s);", (name,email,phone))

def update_customer(customer_id,name,email,phone):
    _write("""UPDATE customers SET name=%s,email=%s,phone=%s WHERE customer_id=%s;""",
           (name,email,phone,customer_id))

def customer_has_sales(customer_id):
    return _run_fetch("SELECT sale_id FROM sales WHERE customer_id=%s LIMIT 1;",
                      (customer_id,), one=True)

def delete_customer(customer_id):
    _write("DELETE FROM customers WHERE customer_id=%s;", (customer_id,))

def _write(sql, params):
    conn = connect_db()
    if conn is None: raise RuntimeError("Database connection failed")
    try:
        with conn.cursor() as cur: cur.execute(sql, params)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally: conn.close()
