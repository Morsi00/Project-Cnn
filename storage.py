import json
import sqlite3
from contextlib import closing

import config


def _run(sql, args=()):
    with closing(sqlite3.connect(config.DB_PATH)) as db, db:
        return db.execute(sql, args).fetchall()


def init():
    _run("CREATE TABLE IF NOT EXISTS inspections (id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT)")


def create(data):
    with closing(sqlite3.connect(config.DB_PATH)) as db, db:
        return db.execute("INSERT INTO inspections (data) VALUES (?)", (json.dumps(data),)).lastrowid


def get(inspection_id):
    rows = _run("SELECT data FROM inspections WHERE id = ?", (inspection_id,))
    return {"inspection_id": inspection_id, **json.loads(rows[0][0])} if rows else None


def update(inspection_id, data):
    data = {k: v for k, v in data.items() if k != "inspection_id"}
    _run("UPDATE inspections SET data = ? WHERE id = ?", (json.dumps(data), inspection_id))


def latest_id():
    return _run("SELECT MAX(id) FROM inspections")[0][0]
