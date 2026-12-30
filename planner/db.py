import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL COLLATE NOCASE,
 password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'student', session_hours REAL NOT NULL DEFAULT 1.5);
CREATE TABLE IF NOT EXISTS courses(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users ON DELETE CASCADE,
 code TEXT NOT NULL, name TEXT NOT NULL, UNIQUE(user_id, code));
CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users ON DELETE CASCADE,
 course_id INTEGER NOT NULL REFERENCES courses ON DELETE CASCADE, title TEXT NOT NULL, due TEXT NOT NULL,
 importance INTEGER NOT NULL CHECK(importance BETWEEN 1 AND 5), effort REAL NOT NULL CHECK(effort > 0),
 done_hours REAL NOT NULL DEFAULT 0 CHECK(done_hours >= 0), status TEXT NOT NULL DEFAULT 'Pending');
CREATE TABLE IF NOT EXISTS deps(task_id INTEGER REFERENCES tasks ON DELETE CASCADE,
 prereq_id INTEGER REFERENCES tasks ON DELETE CASCADE, PRIMARY KEY(task_id, prereq_id), CHECK(task_id != prereq_id));
CREATE TABLE IF NOT EXISTS availability(user_id INTEGER REFERENCES users ON DELETE CASCADE, weekday INTEGER,
 hours REAL NOT NULL CHECK(hours BETWEEN 0 AND 24), PRIMARY KEY(user_id, weekday));
"""

def connect(path="planner.db"):
    con = sqlite3.connect(path, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(SCHEMA)
    return con
