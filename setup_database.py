import sqlite3

# connect to the database file, create automatically if DNE
conn = sqlite3.connect('transactions.db')

# cursor: object that lets you send SQL commands to the database
cursor = conn.cursor()

# --- CREATE TRANSACTIONS TABLE ---
# IF NOT EXISTS: prevents error if script run multiple times
cursor.execute('''
    CREATE TABLE IF NOT EXISTS transactions(
    transaction_id TEXT PRIMARY KEY,
    date TEXT,
    merchant_name TEXT,
    amount REAL,
    plaid_category TEXT,
    category TEXT,
    subcategory TEXT
    )
''')

# commit: save changes made
conn.commit()

# close connection once done
conn.close()

print("✅ Database 'transactions.db' is set up with the 'transactions' table.")

