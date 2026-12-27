"""SQLite persistence layer (Python standard library only).

Tables:
  citizens(id, full_name, cnic UNIQUE, father_name, dob, gender,
           address, family_id, contact, parent_cnic, created_at)
  tokens(id, token_number UNIQUE, citizen_name, cnic, service,
         category, status[waiting|called], created_at, called_at)

All demo data is fictional. No real NADRA system is contacted.
"""
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nadra.db")

CITIZEN_FIELDS = ["full_name", "cnic", "father_name", "dob", "gender",
                  "address", "family_id", "contact", "parent_cnic"]


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(seed=True):
    conn = get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS citizens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            cnic TEXT NOT NULL UNIQUE,
            father_name TEXT NOT NULL,
            dob TEXT NOT NULL,
            gender TEXT NOT NULL,
            address TEXT NOT NULL,
            family_id TEXT NOT NULL,
            contact TEXT NOT NULL,
            parent_cnic TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token_number TEXT NOT NULL UNIQUE,
            citizen_name TEXT NOT NULL,
            cnic TEXT,
            service TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'normal',
            status TEXT NOT NULL DEFAULT 'waiting',
            created_at TEXT DEFAULT (datetime('now')),
            called_at TEXT
        );
    """)
    conn.commit()
    if seed:
        count = conn.execute("SELECT COUNT(*) FROM citizens").fetchone()[0]
        if count == 0:
            conn.executemany(
                f"INSERT INTO citizens ({', '.join(CITIZEN_FIELDS)}) "
                f"VALUES ({', '.join('?' * len(CITIZEN_FIELDS))})",
                SEED_CITIZENS,
            )
            conn.commit()
    conn.close()


# Fictional demo citizens: 3 families, parent_cnic builds the family tree.
# (full_name, cnic, father_name, dob, gender, address, family_id, contact, parent_cnic)
SEED_CITIZENS = [
    ("Muhammad Aslam", "35202-1111111-1", "Haji Ramzan", "1962-03-14", "Male",
     "House 12, Street 4, Model Town, Lahore", "FAM-001", "0300-1111111", None),
    ("Fatima Aslam", "35202-2222222-2", "Abdul Rasheed", "1966-07-02", "Female",
     "House 12, Street 4, Model Town, Lahore", "FAM-001", "0300-2222222", None),
    ("Ahmed Aslam", "35202-3333333-3", "Muhammad Aslam", "1990-11-20", "Male",
     "House 12, Street 4, Model Town, Lahore", "FAM-001", "0321-3333333", "35202-1111111-1"),
    ("Ayesha Aslam", "35202-4444444-4", "Muhammad Aslam", "1994-05-09", "Female",
     "House 12, Street 4, Model Town, Lahore", "FAM-001", "0321-4444444", "35202-1111111-1"),
    ("Ali Ahmed", "35202-5555555-5", "Ahmed Aslam", "2018-01-25", "Male",
     "House 12, Street 4, Model Town, Lahore", "FAM-001", "0321-3333333", "35202-3333333-3"),
    ("Zainab Ahmed", "35202-6666666-6", "Ahmed Aslam", "2021-09-30", "Female",
     "House 12, Street 4, Model Town, Lahore", "FAM-001", "0321-3333333", "35202-3333333-3"),
    ("Ghulam Mustafa", "61101-7777777-7", "Allah Ditta", "1958-12-01", "Male",
     "House 8, Sector G-9, Islamabad", "FAM-002", "0333-7777777", None),
    ("Shazia Mustafa", "61101-8888888-8", "Noor Muhammad", "1963-04-18", "Female",
     "House 8, Sector G-9, Islamabad", "FAM-002", "0333-8888888", None),
    ("Bilal Mustafa", "61101-9999999-9", "Ghulam Mustafa", "1988-08-15", "Male",
     "House 8, Sector G-9, Islamabad", "FAM-002", "0345-9999999", "61101-7777777-7"),
    ("Hira Bilal", "61101-1010101-0", "Sajid Mehmood", "1992-02-11", "Female",
     "House 8, Sector G-9, Islamabad", "FAM-002", "0345-1010101", None),
    ("Usman Bilal", "61101-1212121-1", "Bilal Mustafa", "2016-06-21", "Male",
     "House 8, Sector G-9, Islamabad", "FAM-002", "0345-9999999", "61101-9999999-9"),
    ("Khadija Bibi", "42101-1313131-2", "Muhammad Yousuf", "1955-10-05", "Female",
     "Flat 3-B, Clifton Block 5, Karachi", "FAM-003", "0312-1313131", None),
    ("Imran Sheikh", "42101-1414141-3", "Abdul Sheikh", "1985-03-27", "Male",
     "Flat 3-B, Clifton Block 5, Karachi", "FAM-003", "0312-1414141", "42101-1313131-2"),
    ("Mahnoor Imran", "42101-1515151-4", "Imran Sheikh", "2012-12-12", "Female",
     "Flat 3-B, Clifton Block 5, Karachi", "FAM-003", "0312-1414141", "42101-1414141-3"),
    ("Hamza Imran", "42101-1616161-5", "Imran Sheikh", "2015-07-19", "Male",
     "Flat 3-B, Clifton Block 5, Karachi", "FAM-003", "0312-1414141", "42101-1414141-3"),
]


def row_to_dict(row):
    return dict(row) if row is not None else None


def all_citizens():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM citizens ORDER BY id").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_citizen(citizen_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM citizens WHERE id = ?", (citizen_id,)).fetchone()
    conn.close()
    return row_to_dict(row)


def get_citizen_by_cnic(cnic):
    conn = get_connection()
    row = conn.execute("SELECT * FROM citizens WHERE cnic = ?", (cnic,)).fetchone()
    conn.close()
    return row_to_dict(row)


def insert_citizen(data):
    conn = get_connection()
    cursor = conn.execute(
        f"INSERT INTO citizens ({', '.join(CITIZEN_FIELDS)}) "
        f"VALUES ({', '.join('?' * len(CITIZEN_FIELDS))})",
        [data.get(f) for f in CITIZEN_FIELDS],
    )
    conn.commit()
    citizen = get_citizen(cursor.lastrowid)
    conn.close()
    return citizen


def update_citizen(citizen_id, data):
    assignments = ", ".join(f"{f} = ?" for f in CITIZEN_FIELDS)
    conn = get_connection()
    conn.execute(f"UPDATE citizens SET {assignments} WHERE id = ?",
                 [data.get(f) for f in CITIZEN_FIELDS] + [citizen_id])
    conn.commit()
    conn.close()
    return get_citizen(citizen_id)


def delete_citizen(citizen_id):
    conn = get_connection()
    conn.execute("DELETE FROM citizens WHERE id = ?", (citizen_id,))
    conn.commit()
    conn.close()


def restore_citizen(data):
    """Re-insert a deleted citizen keeping its original id (undo)."""
    fields = ["id"] + CITIZEN_FIELDS
    conn = get_connection()
    conn.execute(
        f"INSERT OR REPLACE INTO citizens ({', '.join(fields)}) "
        f"VALUES ({', '.join('?' * len(fields))})",
        [data.get(f) for f in fields],
    )
    conn.commit()
    conn.close()
    return get_citizen(data["id"])
