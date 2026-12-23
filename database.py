import sqlite3

DB_NAME = "invoices.db"


def init_db():
    connection = sqlite3.connect(DB_NAME)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor TEXT,
            invoice_number TEXT,
            invoice_date TEXT,
            subtotal REAL,
            tax REAL,
            total REAL,
            status TEXT,
            issues TEXT
        )
    """)

    connection.commit()
    connection.close()


def invoice_exists(vendor, number):
    connection = sqlite3.connect(DB_NAME)

    result = connection.execute("""
        SELECT 1 FROM invoices
        WHERE LOWER(TRIM(vendor)) = LOWER(TRIM(?))
        AND LOWER(TRIM(invoice_number)) = LOWER(TRIM(?))
        LIMIT 1
    """, (vendor, number)).fetchone()

    connection.close()
    return result is not None


def save_invoice(invoice, result):
    connection = sqlite3.connect(DB_NAME)

    connection.execute("""
        INSERT INTO invoices (
            vendor, invoice_number, invoice_date,
            subtotal, tax, total, status, issues
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        invoice.get("vendor", ""),
        invoice.get("invoice_number", ""),
        invoice.get("invoice_date", ""),
        invoice.get("subtotal", 0),
        invoice.get("tax", 0),
        invoice.get("total", 0),
        result.get("status", "Needs Review"),
        ", ".join(result.get("issues", []))
    ))

    connection.commit()
    connection.close()


def get_invoice_history():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row

    cursor = connection.execute(
        "SELECT * FROM invoices ORDER BY id DESC"
    )

    history = [dict(row) for row in cursor.fetchall()]

    connection.close()
    return history