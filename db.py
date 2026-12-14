"""Database layer for School Uniform Size & Swap Finder (SQLite, no Flet here)."""
import hashlib
import os
import secrets
import sqlite3

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "uniforms.db")


def _connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def run(sql, params=()):
    """Run an INSERT/UPDATE/DELETE and return the new row id."""
    con = _connect()
    try:
        cur = con.execute(sql, params)
        con.commit()
        return cur.lastrowid
    finally:
        con.close()


def fetch(sql, params=()):
    """Run a SELECT and return a list of dicts."""
    con = _connect()
    try:
        return [dict(r) for r in con.execute(sql, params).fetchall()]
    finally:
        con.close()


def hash_password(password, salt):
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def init_db():
    run("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            username TEXT NOT NULL UNIQUE,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            phone TEXT NOT NULL)""")
    run("""CREATE TABLE IF NOT EXISTS uniforms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id INTEGER NOT NULL REFERENCES users(id),
            school TEXT NOT NULL,
            item_type TEXT NOT NULL,
            size TEXT NOT NULL,
            condition TEXT NOT NULL,
            gender TEXT NOT NULL,
            photo TEXT,
            status TEXT NOT NULL DEFAULT 'available')""")
    run("""CREATE TABLE IF NOT EXISTS swaps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uniform_id INTEGER NOT NULL REFERENCES uniforms(id),
            requester_id INTEGER NOT NULL REFERENCES users(id),
            offered_id INTEGER REFERENCES uniforms(id),
            status TEXT NOT NULL DEFAULT 'pending')""")
    if not fetch("SELECT id FROM users LIMIT 1"):
        seed_demo_data()


def seed_demo_data():
    """Adds two demo users and a few uniforms so the app is not empty."""
    create_user("Ayesha Khan", "ayesha", "demo123", "0300-1111111")
    create_user("Bilal Ahmed", "bilal", "demo123", "0311-2222222")
    a = fetch("SELECT id FROM users WHERE username='ayesha'")[0]["id"]
    b = fetch("SELECT id FROM users WHERE username='bilal'")[0]["id"]
    add_uniform(a, "City Grammar School", "Shirt", "Age 10-11", "Like new", "Boys", "samples/shirt.png")
    add_uniform(a, "City Grammar School", "Blazer", "Age 12-13", "Good", "Unisex", "samples/blazer.png")
    add_uniform(b, "Lahore Public School", "Skirt", "Age 8-9", "Good", "Girls", "samples/skirt.png")
    add_uniform(b, "Lahore Public School", "Trousers", "Age 10-11", "Fair", "Boys", "samples/trousers.png")
    add_uniform(b, "Lahore Public School", "Sweater", "M", "Like new", "Unisex", "samples/sweater.png")


# ---------- users ----------
def create_user(name, username, password, phone):
    """Returns (ok, message)."""
    if fetch("SELECT id FROM users WHERE username=?", (username,)):
        return False, "That username is already taken."
    salt = secrets.token_hex(8)
    run("INSERT INTO users (name, username, salt, password_hash, phone) VALUES (?,?,?,?,?)",
        (name, username, salt, hash_password(password, salt), phone))
    return True, "Account created."


def check_login(username, password):
    """Returns the user dict if correct, otherwise None."""
    rows = fetch("SELECT * FROM users WHERE username=?", (username,))
    if not rows:
        return None
    user = rows[0]
    if hash_password(password, user["salt"]) == user["password_hash"]:
        return user
    return None


# ---------- uniforms ----------
def add_uniform(owner_id, school, item_type, size, condition, gender, photo=None):
    return run("""INSERT INTO uniforms (owner_id, school, item_type, size, condition, gender, photo)
                  VALUES (?,?,?,?,?,?,?)""",
               (owner_id, school, item_type, size, condition, gender, photo))


def search_uniforms(text="", size="All", item_type="All"):
    sql = """SELECT u.*, o.name AS owner_name FROM uniforms u
             JOIN users o ON o.id = u.owner_id WHERE u.status='available'"""
    params = []
    if size != "All":
        sql += " AND u.size=?"
        params.append(size)
    if item_type != "All":
        sql += " AND u.item_type=?"
        params.append(item_type)
    if text.strip():
        sql += " AND (u.school LIKE ? OR u.item_type LIKE ?)"
        like = f"%{text.strip()}%"
        params += [like, like]
    sql += " ORDER BY u.id DESC"
    return fetch(sql, params)


def my_uniforms(owner_id, only_available=False):
    sql = "SELECT * FROM uniforms WHERE owner_id=?"
    if only_available:
        sql += " AND status='available'"
    return fetch(sql + " ORDER BY id DESC", (owner_id,))


def delete_uniform(uniform_id):
    run("DELETE FROM swaps WHERE uniform_id=? OR offered_id=?", (uniform_id, uniform_id))
    run("DELETE FROM uniforms WHERE id=?", (uniform_id,))


# ---------- swaps ----------
def create_swap(uniform_id, requester_id, offered_id=None):
    """Returns (ok, message)."""
    item = fetch("SELECT * FROM uniforms WHERE id=?", (uniform_id,))
    if not item or item[0]["status"] != "available":
        return False, "Sorry, this item is no longer available."
    if item[0]["owner_id"] == requester_id:
        return False, "You cannot request your own item."
    if fetch("SELECT id FROM swaps WHERE uniform_id=? AND requester_id=? AND status='pending'",
             (uniform_id, requester_id)):
        return False, "You already sent a request for this item."
    run("INSERT INTO swaps (uniform_id, requester_id, offered_id) VALUES (?,?,?)",
        (uniform_id, requester_id, offered_id))
    return True, "Swap request sent!"


def incoming_requests(owner_id):
    return fetch("""SELECT s.*, u.school, u.item_type, u.size,
                           r.name AS other_name, r.phone AS other_phone,
                           o.item_type AS o_type, o.size AS o_size, o.school AS o_school
                    FROM swaps s
                    JOIN uniforms u ON u.id = s.uniform_id
                    JOIN users r ON r.id = s.requester_id
                    LEFT JOIN uniforms o ON o.id = s.offered_id
                    WHERE u.owner_id=? ORDER BY s.id DESC""", (owner_id,))


def outgoing_requests(requester_id):
    return fetch("""SELECT s.*, u.school, u.item_type, u.size,
                           ow.name AS other_name, ow.phone AS other_phone,
                           o.item_type AS o_type, o.size AS o_size, o.school AS o_school
                    FROM swaps s
                    JOIN uniforms u ON u.id = s.uniform_id
                    JOIN users ow ON ow.id = u.owner_id
                    LEFT JOIN uniforms o ON o.id = s.offered_id
                    WHERE s.requester_id=? ORDER BY s.id DESC""", (requester_id,))


def accept_swap(swap_id):
    swap = fetch("SELECT * FROM swaps WHERE id=?", (swap_id,))[0]
    run("UPDATE swaps SET status='accepted' WHERE id=?", (swap_id,))
    run("UPDATE uniforms SET status='swapped' WHERE id=?", (swap["uniform_id"],))
    if swap["offered_id"]:
        run("UPDATE uniforms SET status='swapped' WHERE id=?", (swap["offered_id"],))
    run("UPDATE swaps SET status='declined' WHERE uniform_id=? AND status='pending' AND id!=?",
        (swap["uniform_id"], swap_id))


def decline_swap(swap_id):
    run("UPDATE swaps SET status='declined' WHERE id=?", (swap_id,))


def cancel_swap(swap_id):
    run("UPDATE swaps SET status='cancelled' WHERE id=?", (swap_id,))
