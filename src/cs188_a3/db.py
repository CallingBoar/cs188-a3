import sqlite3
from contextlib import closing


class Database:
    def __init__(self, db_path = "activity_3.db"):
        self.conn = sqlite3.connect(db_path)
        self.create_users_table()
        self.create_locations_table()

    def create_users_table(self):
        with self.conn:
            self.conn.execute("""CREATE TABLE IF NOT EXISTS Users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )""")

    def create_locations_table(self):
        with self.conn:
            self.conn.execute("""CREATE TABLE IF NOT EXISTS Locations (
                location_id INTEGER PRIMARY KEY AUTOINCREMENT,
                latitude TEXT NOT NULL,
                longitude TEXT NOT NULL,
                user_id TEXT NOT NULL,
                CONSTRAINT fk_Users
                FOREIGN KEY (user_id)
                REFERENCES Users(user_id)
            )""")

    def add_user(self, username: str, hashed_pwd: str) -> str | bool:
        try:
            with self.conn, closing(self.conn.cursor()) as cursor:
                cursor.execute(
                    "INSERT INTO Users (username, password) VALUES (?, ?)",
                    (username, hashed_pwd)
                )
                row = cursor.execute(
                    "SELECT user_id FROM Users WHERE username = ?",
                    (username,)
                ).fetchone()
            return row[0] 
        except sqlite3.IntegrityError:
            return False
        
    def get_password(self, username: str) -> str | None:
        with self.conn, closing(self.conn.cursor()) as cursor:
            row = cursor.execute(
                "SELECT password FROM Users WHERE username = ?",
                (username,)
            ).fetchone()
            return row[0] if row is not None else None
        
    def delete_user(self, username: str) -> None:
        with self.conn, closing(self.conn.cursor()) as cursor:
            cursor.execute(
                "DELETE FROM Users WHERE username = ?",
                (username,)
            )

    def get_coords(self, username: str, location_id: int):
        with self.conn, closing(self.conn.cursor()) as cursor:
            row = cursor.execute(
                "SELECT latitude, longitude FROM Locations WHERE location_id = ? AND user_id = (SELECT user_id FROM Users WHERE username = ?)",
                (location_id, username)
            ).fetchone()
            return row[0], row[1]
        
    def get_coords_all(self, username: str):
        with self.conn, closing(self.conn.cursor()) as cursor:
            row = cursor.execute(
                "SELECT latitude, longitude FROM Locations WHERE user_id = (SELECT user_id FROM Users WHERE username = ?)",
                (username,)
            ).fetchall()
            return row
        
    def update_location(self, location_id: str, latitude: str, longitude: str, username: str) -> None:
        with self.conn, closing(self.conn.cursor()) as cursor:
            cursor.execute(
                "UPDATE Locations SET latitude = ?, longitude = ? WHERE location_id = ?",
                (latitude, longitude, location_id)
            )

    def add_location(self, username: str, latitude: float, longitude: float):
        with self.conn, closing(self.conn.cursor()) as cursor:
            cursor.execute(
                "INSERT INTO Locations (latitude, longitude, user_id) VALUES (?, ?, (SELECT user_id FROM Users WHERE username = ?))",
                (latitude, longitude, username)
            )
            row = cursor.execute(
                "SELECT location_id FROM Locations WHERE latitude = ? AND longitude = ? AND user_id = (SELECT user_id FROM Users WHERE username = ?)",
                (latitude, longitude, username)
            ).fetchone()
            return row[0]

    def delete_location(self, location_id:str) -> None:
        with self.conn, closing(self.conn.cursor()) as cursor:
            cursor.execute(
                "DELETE FROM Locations WHERE location_id = ?",
                (location_id,)
            )

    def check_ownership(self, location_id: str, username: str) -> bool | None:
        with self.conn, closing(self.conn.cursor()) as cursor:
            row = cursor.execute(
                    "SELECT latitude, longitude FROM Locations WHERE location_id = ?",
                    (location_id,)
                ).fetchone()
            if row == None:
                return None
            row = cursor.execute(
                    "SELECT latitude, longitude FROM Locations WHERE location_id = ? AND  user_id = (SELECT user_id FROM Users WHERE username = ?)",
                    (location_id, username)
                ).fetchone()
            if row == None:
                return False
            return True