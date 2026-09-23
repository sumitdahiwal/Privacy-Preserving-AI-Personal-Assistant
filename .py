import sqlite3

conn = sqlite3.connect("backend/database/users.db")
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(reminders)")
print(cursor.fetchall())