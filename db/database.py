import sqlite3
from contextlib import contextmanager
from pathlib import Path
from config import DATABASE
from db.seed import PRODUCTS

class Database:
    def __init__(self, path=DATABASE):
        self.path = Path(path)

    @contextmanager
    def connection(self, write=False):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute('PRAGMA foreign_keys = ON')
        try:
            if write:
                conn.execute('BEGIN IMMEDIATE')
            yield conn
            if write:
                conn.commit()
        except Exception:
            if write:
                conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self):
        schema = Path(__file__).with_name('schema.sql').read_text(encoding='utf-8')
        with self.connection() as conn:
            conn.executescript(schema)
        with self.connection(write=True) as conn:
            if not conn.execute("SELECT 1 FROM metadata WHERE key='seed_v1'").fetchone():
                conn.executemany('INSERT INTO products(name,category,description,price_cents,stock,image) VALUES(?,?,?,?,?,?)', PRODUCTS)
                conn.execute("INSERT INTO metadata VALUES('seed_v1','1')")
