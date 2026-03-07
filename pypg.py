import psycopg2 as pg

try:
    #connection establishment
    conn = pg.connect(
        host="localhost", 
        database="postgres", 
        user="postgres", 
        password="postgres", 
        port="5432")

    #cursor object creation - to execute sql queries
    cur = conn.cursor()

    cur.execute("""CREATE TABLE IF NOT EXISTS person (
        id INT PRIMARY KEY,
        name VARCHAR(50) NOT NULL,
        age INT NOT NULL,
        gender VARCHAR(10) NOT NULL
        )""")
    
    cur.execute("""INSERT INTO person (id, name, age, gender) VALUES
    (1, 'Mike', 30, 'm'),
    (2, 'Lisa', 30, 'f'),
    (3, 'John', 54, 'm'),
    (4, 'Bob', 80, 'm'),
    (5, 'Julie', 40, 'f')
    """)

    conn.commit() #to save changes in the database
    print("Table created successfully")
    
except Exception as e:
    print(e)
    
finally:
    if conn:
        cur.close()
        conn.close()


