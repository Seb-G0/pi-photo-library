import sqlite3
from pathlib import Path

from flask import abort, g

from utils.storage import Storage

SCHEMA = Path(__file__).parent.parent / "schema.sql"


class Database:
    @staticmethod
    def connection():
        if "db" not in g:
            g.db = sqlite3.connect(Storage.database())
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA foreign_keys = ON")
        return g.db

    @classmethod
    def init(cls):
        cls.connection().executescript(SCHEMA.read_text())

    @classmethod
    def all(cls, sql, params=()):
        return cls.connection().execute(sql, params).fetchall()

    @classmethod
    def execute(cls, sql, params=()):
        return cls._commit("execute", sql, params)

    @classmethod
    def execute_many(cls, sql, rows):
        return cls._commit("executemany", sql, rows)

    @classmethod
    def _commit(cls, method, sql, params):
        connection = cls.connection()
        cursor = getattr(connection, method)(sql, params)
        connection.commit()
        return cursor

    @staticmethod
    def placeholders(values):
        return ", ".join("?" for _ in values)

    @staticmethod
    def close(_error=None):
        connection = g.pop("db", None)
        if connection:
            connection.close()


class Model:
    table = ""
    select = ""

    def __init__(self, row):
        self.__dict__.update(row)

    @classmethod
    def fetch(cls, clause="", params=()):
        query = cls.select or f"SELECT * FROM {cls.table}"
        return [cls(row) for row in Database.all(f"{query} {clause}", params)]

    @classmethod
    def first(cls, clause, params):
        return next(iter(cls.fetch(clause, params)), None)

    @classmethod
    def get(cls, id):
        return cls.first(f"WHERE {cls.table}.id = ?", (id,))

    @classmethod
    def get_or_404(cls, id):
        return cls.get(id) or abort(404)

    @classmethod
    def insert(cls, **fields):
        columns = ", ".join(fields)
        cursor = Database.execute(f"INSERT INTO {cls.table} ({columns}) VALUES ({Database.placeholders(fields)})", tuple(fields.values()))
        return cls.get(fields.get("id", cursor.lastrowid))

    def update(self, **fields):
        assignments = ", ".join(f"{column} = ?" for column in fields)
        Database.execute(f"UPDATE {self.table} SET {assignments} WHERE id = ?", (*fields.values(), self.id))
        self.__dict__.update(fields)

    def delete(self):
        Database.execute(f"DELETE FROM {self.table} WHERE id = ?", (self.id,))
