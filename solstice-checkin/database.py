import sqlite3

DATABASE = "solstice.db"


def get_connection():
    return sqlite3.connect(DATABASE)


def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendees (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            qr_code TEXT UNIQUE NOT NULL,
            status TEXT NOT NULL,
            print_job_id TEXT
        )
    """)

    connection.commit()
    connection.close()


def seed_attendees():
    connection = get_connection()
    cursor = connection.cursor()

    attendees = [
        (1, "Alice Kamau", "QR001", "NOT_CHECKED_IN", None),
        (2, "Brian Otieno", "QR002", "NOT_CHECKED_IN", None),
        (3, "Carol Wanjiku", "QR003", "NOT_CHECKED_IN", None)
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO attendees
        (id, name, qr_code, status, print_job_id)
        VALUES (?, ?, ?, ?, ?)
    """, attendees)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    create_tables()
    seed_attendees()
    print("Solstice database ready.")