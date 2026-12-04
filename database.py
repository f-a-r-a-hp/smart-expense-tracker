
import sqlite3
import os

# Database file location
DB_PATH = os.path.join("data", "expenses.db")


# Connect to database
def get_connection():
    os.makedirs("data", exist_ok=True)
    return sqlite3.connect(DB_PATH)


# Create database table
def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_type TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            transaction_date DATE NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Add new transaction
def add_transaction(transaction_type, amount, category,
                    description, transaction_date):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO transactions
        (transaction_type, amount, category,
         description, transaction_date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        transaction_type,
        amount,
        category,
        description,
        transaction_date
    ))

    conn.commit()
    conn.close()


# Get all transactions
def get_all_transactions():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM transactions
        ORDER BY transaction_date DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records


# Delete transaction
def delete_transaction(transaction_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM transactions WHERE id = ?",
        (transaction_id,)
    )

    conn.commit()
    conn.close()
