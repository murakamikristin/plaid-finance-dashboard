import joblib

# load the trained model
model = joblib.load('transaction_classifier.joblib')

print("✅ Model loaded successfully!")

# create list of new unseen transactions
new_transactions = ['Safeway', 'Lyft', 'Delta Airlines', "Peet's Coffee"]

# predict categories using model
predicted_categories = model.predict(new_transactions)

print("\n--- Model Predictions ---")

for transaction, category in zip(new_transactions, predicted_categories):
    print(f" '{transaction}' was categorized as: {category}")


