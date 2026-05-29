import sqlite3

DB_FILE = "database.db"

def dict_factory(cursor, row):
    result = {}
    for idx, col in enumerate(cursor.description):
        column_name = col[0]
        value = row[idx]
        result[column_name] = value
    return result
    
def init_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = dict_factory
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Library(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            year INTEGER,
            genre TEXT
        )
    """)
    conn.commit()
    conn.close()
    print("---------------------------------")
    print("Database initialised successfully")
    print("---------------------------------")


if __name__ == "__main__":
    init_db()
