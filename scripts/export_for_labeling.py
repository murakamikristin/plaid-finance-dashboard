import sqlite3
import pandas as pd

# connect to sqlite database
conn = sqlite3.connect('transactions.db')

# use pandas to read table into a dataframe
df = pd.read_sql_query("SELECT * FROM transactions", conn)

# add new column for categories to fill in manually
df['category'] = ''
df['subcategory'] = ''

# save dataframe to new csv file
df.to_csv('data/transactions_to_label.csv', index = False)

# close connection
conn.close()

print(f"✅ Successfully exported {len(df)} transactions to 'transactions_to_label.csv'")
print("➡️ Next step: Download the file, add your categories, and save it.")

