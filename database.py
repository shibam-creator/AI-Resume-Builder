import sqlite3

def create_database():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Resume Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS resumes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        phone TEXT,
        linkedin TEXT,
        skills TEXT,
        education TEXT,
        projects TEXT
    )
    """)

    # Portfolio Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS portfolios(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        slug TEXT UNIQUE,
        name TEXT,
        about TEXT,
        skills TEXT,
        projects TEXT,
        github TEXT,
        linkedin TEXT
    )
    """)

    conn.commit()
    conn.close()