import os
import sqlite3
import hashlib
from config import DB_PATH, BLOOD_GROUPS


def get_connection():
    folder = os.path.dirname(DB_PATH)
    if folder:
        os.makedirs(folder, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.execute('PRAGMA foreign_keys=ON')
    return con


def hash_password(password):
    return hashlib.sha256(str(password).encode('utf-8')).hexdigest()


def _add_column_if_missing(con, table, column, definition):
    existing = {row[1] for row in con.execute(f'PRAGMA table_info({table})')}
    if column not in existing:
        con.execute(f'ALTER TABLE {table} ADD COLUMN {column} {definition}')


def init_db():
    with get_connection() as con:
        con.executescript('''
        CREATE TABLE IF NOT EXISTS Admin(
            admin_id INTEGER PRIMARY KEY, name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS Donors(
            donor_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, age INTEGER NOT NULL, gender TEXT,
            phone TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
            blood_group TEXT NOT NULL, city TEXT NOT NULL, address TEXT,
            password_hash TEXT NOT NULL, share_contact INTEGER NOT NULL DEFAULT 0,
            available INTEGER NOT NULL DEFAULT 1, active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS BloodRequests(
            request_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL, blood_group TEXT NOT NULL,
            hospital TEXT NOT NULL, city TEXT NOT NULL, contact TEXT NOT NULL,
            units INTEGER NOT NULL, request_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending', donor_id INTEGER,
            requester_name TEXT NOT NULL DEFAULT '',
            urgency TEXT NOT NULL DEFAULT 'Normal',
            FOREIGN KEY(donor_id) REFERENCES Donors(donor_id)
        );
        CREATE TABLE IF NOT EXISTS BloodInventory(
            inventory_id INTEGER PRIMARY KEY AUTOINCREMENT,
            blood_group TEXT UNIQUE NOT NULL,
            units INTEGER NOT NULL DEFAULT 0 CHECK(units>=0),
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS DonationRecords(
            donation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            donor_id INTEGER NOT NULL, donation_date TEXT NOT NULL,
            units INTEGER NOT NULL, centre TEXT NOT NULL,
            verified INTEGER NOT NULL DEFAULT 0, notes TEXT,
            FOREIGN KEY(donor_id) REFERENCES Donors(donor_id)
        );
        CREATE TABLE IF NOT EXISTS InventoryTransactions(
            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            blood_group TEXT NOT NULL, change_units INTEGER NOT NULL,
            reason TEXT NOT NULL, reference_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        ''')
        # Backward-compatible migration for databases made by earlier versions.
        _add_column_if_missing(con, 'BloodRequests', 'requester_name', "TEXT NOT NULL DEFAULT ''")
        _add_column_if_missing(con, 'BloodRequests', 'urgency', "TEXT NOT NULL DEFAULT 'Normal'")
        if not con.execute('SELECT 1 FROM Admin LIMIT 1').fetchone():
            con.execute(
                'INSERT INTO Admin(name,email,password_hash) VALUES(?,?,?)',
                ('Administrator', 'admin@bloodbridge.com', hash_password('admin123'))
            )
        for group in BLOOD_GROUPS:
            con.execute('INSERT OR IGNORE INTO BloodInventory(blood_group,units) VALUES(?,0)', (group,))
