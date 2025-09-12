import pandas as pd
# tool for converting text into numbers
from sklearn.feature_extraction.text import TfidfVectorizer
# ML algorithm - classifier
from sklearn.naive_bayes import MultinomialNB
# organizational tool
from sklearn.pipeline import make_pipeline
# save and load objects (trained model)
import joblib

# --- LOAD & PREPARE DATA ---
print("Loading labeled data...")

# load manually labeled data
df = pd.read_csv('data/labeled_transactions.csv')

# drop rows without assigned category
df.dropna(subset = ['category'], inplace = True)

# fill missing merchant_names with empty string
df['merchant_name'] = df['merchant_name'].fillna('')

# features (X): merchant_name | target (y): category
X = df['merchant_name']
y = df['category']

print(f"Loaded {len(df)} labeled transactions to train the model.")

# --- TRAIN THE ML MODEL ---
print("Training the classification model...")

# create a "pipeline" that converts the text to #s then trains a classifier on those #s
model = make_pipeline(
    TfidfVectorizer(),
    MultinomialNB()
)

# train model on entire labeled dataset
model.fit(X, y)

print("Model training complete.")

# --- SAVE TRAINED MODEL ---
# save to a file for reuse later

joblib.dump(model, 'transaction_classifier.joblib')

print("✅ Model saved to 'transaction_classifier.joblib'")
