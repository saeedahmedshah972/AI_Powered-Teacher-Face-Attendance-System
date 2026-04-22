# database.py — All database operations

import sqlite3
from datetime import datetime, date
from config import DB_PATH


# ─────────────────────────────────────────────
# INITIALIZE DATABASE
# ─────────────────────────────────────────────
def init_database():
    """Create attendance table if not exists."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            teacher_name  TEXT    NOT NULL,
            date          TEXT    NOT NULL,
            time          TEXT    NOT NULL,
            UNIQUE(teacher_name, date)
        )
    """)
    conn.commit()
    conn.close()
    print("[DB] ✅ Database ready!")


# ─────────────────────────────────────────────
# LOG ATTENDANCE
# ─────────────────────────────────────────────
def log_attendance(name: str) -> bool:
    """
    Save attendance record for today.
    Returns True if saved, False if already logged today.
    """
    today    = date.today().isoformat()
    now_time = datetime.now().strftime("%H:%M:%S")

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            "INSERT INTO attendance (teacher_name, date, time) VALUES (?, ?, ?)",
            (name, today, now_time)
        )
        conn.commit()
        print(f"[DB] ✅ Attendance saved → {name} at {now_time}")
        return True
    except sqlite3.IntegrityError:
        print(f"[DB] ⚠️  Already logged today → {name}")
        return False
    finally:
        conn.close()


# ─────────────────────────────────────────────
# GET TODAY'S LOGGED NAMES
# ─────────────────────────────────────────────
def get_todays_logged() -> set:
    """Return set of teacher names already logged today."""
    today = date.today().isoformat()
    conn  = sqlite3.connect(DB_PATH)
    cur   = conn.cursor()
    cur.execute("SELECT teacher_name FROM attendance WHERE date = ?", (today,))
    names = {row[0] for row in cur.fetchall()}
    conn.close()
    return names


# ─────────────────────────────────────────────
# GET ALL RECORDS (for dashboard)
# ─────────────────────────────────────────────
def get_all_attendance():
    """Return all attendance records as list of dicts."""
    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()
    cur.execute("SELECT teacher_name, date, time FROM attendance ORDER BY date DESC, time DESC")
    rows = cur.fetchall()
    conn.close()
    return [{"Teacher Name": r[0], "Date": r[1], "Time": r[2]} for r in rows]
# database.py ke niche ye add karein check karne ke liye
if __name__ == "__main__":
    init_database()
    print("Database function is working fine!")