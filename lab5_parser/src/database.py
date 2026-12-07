import sqlite3


class DatabaseRepository:

    def __init__(self, db_path=":memory:"):
        self.conn = sqlite3.connect(db_path)
        self._create_table()

    def _create_table(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                message TEXT NOT NULL
            )
        """)
        self.conn.commit()

    def get_by_id(self, comment_id):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id, name, message FROM comments WHERE id = ?",
            (comment_id,)
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return {"id": row[0], "name": row[1], "message": row[2]}

    def get_by_name(self, username):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id, name, message FROM comments WHERE name = ?",
            (username,)
        )
        return [
            {"id": r[0], "name": r[1], "message": r[2]}
            for r in cursor.fetchall()
        ]

    def add(self, comment_id, username, message):
        if not isinstance(comment_id, int):
            raise TypeError("comment_id должен быть int")
        if not isinstance(username, str) or not isinstance(message, str):
            raise TypeError("username и message должны быть str")
        if len(username) > 256:
            raise ValueError("username не может быть длиннее 256 символов")
        if len(message) > 8096:
            raise ValueError("message не может быть длиннее 8096 символов")
        if len(username) == 0 or len(message) == 0:
            raise ValueError("username и message не могут быть пустыми")

        cursor = self.conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
                (comment_id, username, message)
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            raise ValueError(f"Запись с id={comment_id} уже существует")

    def update(self, comment_id, new_message):
        if not isinstance(new_message, str):
            raise TypeError("new_message должен быть str")
        if len(new_message) > 8096:
            raise ValueError("message не может быть длиннее 8096 символов")
        if len(new_message) == 0:
            raise ValueError("message не может быть пустым")

        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE comments SET message = ? WHERE id = ?",
            (new_message, comment_id)
        )
        self.conn.commit()
        if cursor.rowcount == 0:
            raise ValueError(f"Запись с id={comment_id} не найдена")
        return True

    def delete(self, comment_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM comments WHERE id = ?", (comment_id,))
        self.conn.commit()
        if cursor.rowcount == 0:
            raise ValueError(f"Запись с id={comment_id} не найдена")
        return True

    def close(self):
        self.conn.close()