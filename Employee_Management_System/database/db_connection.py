import psycopg2

def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="ems_db",
        user="postgres",
        password="8669",
        port="5432"
    )
