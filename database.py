import psycopg2

def connect_db():

    try:
        conn = psycopg2.connect(
            host="localhost",
            database="bookstore_db",
            user="postgres",
            password="root",
            port="5432",
        )

        # print("Database connected successfully!")

        return conn

    except psycopg2.Error as e:

        print("Database connection failed:", e)

        return None
