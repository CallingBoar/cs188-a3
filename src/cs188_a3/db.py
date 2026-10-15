import sqlite3
from contextlib import closing


def connect():
    return sqlite3.connect("activity_3.db")
class Database:
    def __init__(self):
        self.conn = connect()
        self.create_users_table()
    def create_users_table(self):
        with self.conn:
            self.conn.execute("""CREATE TABLE IF NOT EXISTS Users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                latitude TEXT NOT NULL,
                longitude TEXT NOT NULL
            )""")
    def add_user(self, username: str, hashed_pwd: str, latitude: str, longitude: str) -> bool:
        try:
            with self.conn, closing(self.conn.cursor()) as cursor:
                cursor.execute(
                    "INSERT INTO users (username, password, latitude, longitude) VALUES (?, ?, ?, ?)",
                    (username, hashed_pwd, latitude, longitude)
                )
            return True
        except sqlite3.IntegrityError:
            return False
    def get_password(self, username: str) -> str | None:
        with self.conn, closing(self.conn.cursor()) as cursor:
            row = cursor.execute(
                "SELECT password FROM users WHERE username = ?",
                (username,)
            ).fetchone()
            return row[0] if row is not None else None
    def get_coords(self, username: str):
        with self.conn, closing(self.conn.cursor()) as cursor:
            row = cursor.execute(
                "SELECT latitude, longitude FROM users WHERE username = ?",
                (username,)
            ).fetchone()
            return row[0], row[1]
    def update_location(self, username: str, latitude: str, longitude: str) -> None:
        with self.conn, closing(self.conn.cursor()) as cursor:
            cursor.execute(
                "UPDATE users SET latitude = ?, longitude = ? WHERE username = ?",
                (latitude, longitude, username)
            )
    def delete_user(self, username: str) -> None:
        with self.conn, closing(self.conn.cursor()) as cursor:
                    cursor.execute(
                        "DELETE FROM WHERE username = ?",
                        (username,)
                    )