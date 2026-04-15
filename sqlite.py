import sqlite3

titles = [
    (1, "the hunger games"),
    (2, "harry potter"),
    (3, "avatar")
]
with sqlite3.connect("books.db") as connection:
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER,
            title TEXT 
        )
    """)
    for id, title in titles:
        cursor.execute("INSERT INTO books values (?, ?)", (id, title))