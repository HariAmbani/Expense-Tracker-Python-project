from db import get_connection

conn = get_connection()
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id SERIAL PRIMARY KEY,
    expense_date DATE NOT NULL,
    product_name TEXT NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    category TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS expense_app_settings (
    id SERIAL PRIMARY KEY,
    current_year INTEGER NOT NULL,
    current_month INTEGER NOT NULL
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS known_categories (
    id SERIAL PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL 
)""")

conn.commit()
cur.close()
conn.close()

print("Expenses table ready.")