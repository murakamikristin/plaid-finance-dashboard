import time
import os
import plaid
import datetime
import sqlite3
import pandas as pd

from plaid.api import plaid_api
from plaid.model.transactions_get_request import TransactionsGetRequest
from plaid.model.transactions_get_request_options import TransactionsGetRequestOptions
from plaid.model.link_token_create_request import LinkTokenCreateRequest
from plaid.model.link_token_create_request_user import LinkTokenCreateRequestUser
from plaid.model.products import Products
from plaid.model.country_code import CountryCode
from plaid.model.sandbox_public_token_create_request import SandboxPublicTokenCreateRequest
from plaid.model.item_public_token_exchange_request import ItemPublicTokenExchangeRequest


# --- CONFIGURATION ---
# Load API keys from Codespaces secrets

PLAID_CLIENT_ID = os.environ.get('PLAID_CLIENT_ID')
PLAID_SECRET = os.environ.get('PLAID_SANDBOX_KEY')
# Use Sandbox key (using free sandbox environment)
PLAID_ENV = 'sandbox'

# PLAID_PRODUCTS = os.getenv('PLAID_PRODUCTS', 'transactions').split(',')
# PLAID_COUNTRY_CODES = os.getenv('PLAID_COUNTRY_CODES', 'US').split(',')

# Configure Plaid client
host = plaid.Environment.Sandbox
configuration = plaid.Configuration(
    host = host,
    api_key = {
        'clientId' : PLAID_CLIENT_ID,
        'secret' : PLAID_SECRET
    } 
)

api_client = plaid.ApiClient(configuration)
client = plaid_api.PlaidApi(api_client)

# --- CREATE A LINK TOKEN ---
# link token: short-lived, secure token used to initialize Plaid Link UI
print("Creating a Link Token...")

link_token_request = LinkTokenCreateRequest(
    user = LinkTokenCreateRequestUser(client_user_id = 'user-id-unique'),
    client_name = 'My Budgeting App',
    products = [Products('transactions')],
    country_codes = [CountryCode('US')],
    language = 'en'
)

link_token_response = client.link_token_create(link_token_request)
link_token = link_token_response['link_token']

print(f"Success! Your Link Token is: {link_token}\n")

# --- EXCHANGE FOR AN ACCESS TOKEN ---
print("Simulating a bank connection to get a public_token...")

sandbox_request = SandboxPublicTokenCreateRequest(
    # default test bank
    institution_id = 'ins_109508',
    initial_products = [Products('transactions')]
)

sandbox_response = client.sandbox_public_token_create(sandbox_request)
public_token = sandbox_response['public_token']

print(f"Success! Your temporary public_token is: {public_token}\n")

print("Exchanging public_token for a permanent access_token...")

exchange_request = ItemPublicTokenExchangeRequest(public_token = public_token)
exchange_response = client.item_public_token_exchange(exchange_request)
access_token = exchange_response['access_token']

print(f"Success! Your permanent access_token is: {access_token}\n")

# --- ADD PAUSE ---
# adding 5 second pause to give Sandbox server time to get ready
print("Waiting for transactions to be ready...")
time.sleep(5)

# --- FETCH TRANSACTIONS & LOAD TO DATABASE ---
# use access_token to pull transaction data

print("Fetching transactions...")

# start date for transactions
start_date = datetime.date(2024, 1, 1)
# end date for transactions
end_date = datetime.date.today()

# fetch batch of transaction
request = TransactionsGetRequest(
    access_token = access_token,
    start_date = start_date,
    end_date = end_date,
    # get up to 500 transactions
    options = TransactionsGetRequestOptions(count = 500)
)

response = client.transactions_get(request)
transactions = response['transactions']

# --- TRANSFORM & LOAD ---

print(f"Pulled {len(transactions)} transactions. Cleaning and loading to database...")

# create list of dictionaries with needed data
cleaned_transactions = []

for t in transactions:
    # join list of categories into a single string
    category_str = ', '.join(t['category']) if t['category'] else None
    cleaned_transactions.append({
        'transaction_id' : t['transaction_id'],
        'date' : t['date'],
        'merchant_name' : t['merchant_name'],
        'amount' : t['amount'],
        'plaid_category' : category_str
    })

# create a pandas dataframe
df = pd.DataFrame(cleaned_transactions)

# connect to sqlite database
conn = sqlite3.connect('transactions.db')
cursor = conn.cursor()

# insert data into table, ignoring duplicates
for index, row in df.iterrows():
    cursor.execute('''
        INSERT OR IGNORE INTO transactions (transaction_id, date, merchant_name, amount, plaid_category)
        VALUES (?, ?, ?, ?, ?)
    ''', (row['transaction_id'], str(row['date']), row['merchant_name'], row['amount'], row['plaid_category']))

# commit: save changes made
conn.commit()
# close connection once done
conn.close()

print(f"✅ Successfully loaded {len(df)} new transactions into 'transactions.db'")



