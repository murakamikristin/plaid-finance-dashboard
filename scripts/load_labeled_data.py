import sqlite3
import pandas as pd

# --- LOAD FINAL LABELED CSV ---
df = pd.read_csv('data/labeled_transactions.csv')
print(f"Loaded {len(df)} final transactions from CSV.")

# --- CONNECT TO DATABASE ---
conn = sqlite3.connect('transactions.db')

# --- REPLACE OLD TABLE WITH NEW DATA ---
# if_exists = 'replace' : drop old table & create new with df data
# index = False : prevents pandas from writing df index as column
df.to_sql('transactions', conn, if_exists = 'replace', index = False)

conn.close()

print("✅ Successfully replaced the data in 'transactions.db' with your final labeled data.")    