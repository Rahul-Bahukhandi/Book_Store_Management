from database import connect_db

def find_admin_by_login(login):
    conn = connect_db()
    if conn is None: raise RuntimeError("Database connection failed")
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT admin_id, username, email, phone, password_hash
                           FROM admins WHERE email=%s OR phone=%s;""", (login, login))
            return cur.fetchone()
    finally: conn.close()

def admin_exists(email, phone):
    conn = connect_db()
    if conn is None: raise RuntimeError("Database connection failed")
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT admin_id FROM admins WHERE email=%s OR phone=%s;", (email, phone))
            return cur.fetchone()
    finally: conn.close()

def create_admin(username, email, phone, password_hash):
    conn = connect_db()
    if conn is None: raise RuntimeError("Database connection failed")
    try:
        with conn.cursor() as cur:
            cur.execute("""INSERT INTO admins (username,email,phone,password_hash)
                           VALUES (%s,%s,%s,%s);""", (username,email,phone,password_hash))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally: conn.close()
