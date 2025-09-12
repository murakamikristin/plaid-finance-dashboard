import sqlite3

conn = sqlite3.connect('transactions.db')
cursor = conn.cursor()

# add new column to store Plaid category
cursor.execute('ALTER TABLE transactions ADD COLUMN plaid_category TEXT')

conn.commit()
conn.close()

print("✅ Added 'plaid_category' column to the database.")