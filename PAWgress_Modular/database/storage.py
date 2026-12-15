"""SQLite schema, account persistence, demo billing and payment updates."""
import json
import sqlite3
from pathlib import Path
from features.validation import ensure
from features.payments.methods import METHODS

# Demo charge in centavos; set to 0 to disable automatic demo bills.
DEFAULT_CENTS = 150000


def connect():
    path = Path(__file__).resolve().parent / 'pawgress.db'
    path.parent.mkdir(exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db


def init():
    with connect() as db:
        db.execute('CREATE TABLE IF NOT EXISTS accounts(email TEXT PRIMARY KEY,record TEXT NOT NULL)')
        db.execute("CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY AUTOINCREMENT,email TEXT NOT NULL REFERENCES accounts(email),description TEXT NOT NULL,pet_name TEXT NOT NULL DEFAULT '',amount_cents INTEGER NOT NULL CHECK(amount_cents>0),method TEXT CHECK(method IN ('Cash','GCash','Bank Transfer','Card')),reference TEXT NOT NULL DEFAULT '',status TEXT NOT NULL DEFAULT 'Unpaid' CHECK(status IN ('Unpaid','Pending','Paid')),created_at TEXT DEFAULT CURRENT_TIMESTAMP,paid_at TEXT,payment_details TEXT NOT NULL DEFAULT '{}')")
        if 'payment_details' not in {r[1] for r in db.execute('PRAGMA table_info(payments)')}:
            db.execute("ALTER TABLE payments ADD COLUMN payment_details TEXT NOT NULL DEFAULT '{}'")


def load():
    with connect() as db:
        return {r['email']: json.loads(r['record']) for r in db.execute('SELECT * FROM accounts')}


def save_account(email, record):
    with connect() as db:
        db.execute('INSERT INTO accounts VALUES (?,?) ON CONFLICT(email) DO UPDATE SET record=excluded.record', (email, json.dumps(record)))


def bills(email=None):
    with connect() as db:
        return [dict(r) for r in db.execute('SELECT * FROM payments' + (' WHERE email=?' if email is not None else '') + ' ORDER BY id DESC', (email,) if email is not None else ())]


def demo_bill(email):
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        account = db.execute('SELECT record FROM accounts WHERE email=?', (email,)).fetchone()
        pets = json.loads(account['record'])['data']['pets'] if account else []
        if pets and DEFAULT_CENTS and (not db.execute('SELECT 1 FROM payments WHERE email=?', (email,)).fetchone()):
            db.execute('INSERT INTO payments(email,description,pet_name,amount_cents) VALUES (?,?,?,?)', (email, 'Demo rehabilitation session', pets[0]['name'], DEFAULT_CENTS))


def choose_payment(email, bill_id, method, values):
    ensure(method in METHODS, 'Choose Cash or GCash.')
    details = METHODS[method].validate(values)
    with connect() as db:
        if db.execute("UPDATE payments SET method=?,reference=?,payment_details=?,status='Pending' WHERE id=? AND email=? AND status!='Paid'", (method, details.pop('reference', ''), json.dumps(details), bill_id, email)).rowcount != 1:
            raise ValueError('Bill is no longer payable.')
