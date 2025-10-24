import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "chinook.db")

try:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print("Tables in database:")
        for t in tables:
            print(t[0])
except sqlite3.Error as e:
    print(f"Database connection failed: {e}")