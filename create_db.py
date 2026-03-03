import sqlite3

conn = sqlite3.connect("sales.db")
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS sales")

cursor.execute("""
CREATE TABLE sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product TEXT,
    district TEXT,
    amount INTEGER,
    date TEXT
)
""")

data = [
    ("Laptop", "Hyderabad", 50000, "2026-03-01"),
    ("Mobile", "Warangal", 20000, "2026-03-02"),
    ("Tablet", "Karimnagar", 15000, "2026-03-02"),
    ("TV", "Hyderabad", 30000, "2026-03-03"),
    ("Watch", "Warangal", 10000, "2026-03-03")
]

cursor.executemany(
    "INSERT INTO sales (product, district, amount, date) VALUES (?, ?, ?, ?)",
    data
)

conn.commit()
conn.close()

print("Database Updated Successfully!")