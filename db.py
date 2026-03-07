import psycopg2 as pg

def get_connection():
    return pg.connect(
        host="localhost",
        database="postgres",
        user="postgres",
        password="postgres",
        port="5432"
    )