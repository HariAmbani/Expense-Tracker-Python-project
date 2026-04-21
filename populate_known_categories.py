from db import get_connection

def populate_known_categories():
    conn = get_connection()
    cur = conn.cursor()

    # Insert only new products (no duplicates)
    cur.execute("""
        INSERT INTO known_categories (product_name, category)
        SELECT DISTINCT e.product_name, e.category
        FROM expenses e
        WHERE NOT EXISTS (
            SELECT 1 
            FROM known_categories kc
            WHERE kc.product_name = e.product_name
        )
    """)

    conn.commit()

    print("Known categories updated successfully.")

    cur.close()
    conn.close()


if __name__ == "__main__":
    populate_known_categories()