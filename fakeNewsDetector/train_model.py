import os
import re
import string
import json
import sqlite3
import joblib
import pandas as pd
import numpy as np
import nltk

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

from dataset.prepare_dataset import ensure_dataset, MERGED_PATH

# Gracefully load stopwords and lemmatizer without blocking network downloads
try:
    STOP_WORDS = set(stopwords.words('english'))
except Exception:
    STOP_WORDS = {"a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are", "aren't", "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", "but", "by", "can't", "cannot", "could", "couldn't", "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during", "each", "few", "for", "from", "further", "had", "hadn't", "has", "hasn't", "have", "haven't", "having", "he", "he'd", "he'll", "he's", "her", "here", "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i", "i'd", "i'll", "i'm", "i've", "if", "in", "into", "is", "isn't", "it", "it's", "its", "itself", "let's", "me", "more", "most", "mustn't", "my", "myself", "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "ought", "our", "ours", "ourselves", "out", "over", "own", "same", "shan't", "she", "she'd", "she'll", "she's", "should", "shouldn't", "so", "some", "such", "than", "that", "that's", "the", "their", "theirs", "them", "themselves", "then", "there", "there's", "these", "they", "they'd", "they'll", "they're", "they've", "this", "those", "through", "to", "too", "under", "until", "up", "very", "was", "wasn't", "we", "we'd", "we'll", "we're", "we've", "were", "weren't", "what", "what's", "when", "when's", "where", "where's", "which", "while", "who", "who's", "whom", "why", "why's", "with", "won't", "would", "wouldn't", "you", "you'd", "you'll", "you're", "you've", "your", "yours", "yourself", "yourselves"}

try:
    LEMMATIZER = WordNetLemmatizer()
except Exception:
    LEMMATIZER = None

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model")
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "database.db")
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "schema.sql")
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def clean_text(text):
    """
    Comprehensive Text Cleaning Pipeline:
    1. Lowercase conversion
    2. URL Removal
    3. HTML tag removal
    4. Punctuation Removal
    5. Number Removal
    6. Tokenization & Stopword Removal
    7. Lemmatization
    """
    if not isinstance(text, str):
        return ""
    
    # 1. Lowercase conversion
    text = text.lower()
    
    # 2. URL removal
    text = re.sub(r'https?://\S+|www\.\S+', '', text)
    
    # 3. HTML tag removal
    text = re.sub(r'<.*?>', '', text)
    
    # 4. Remove punctuation
    text = text.translate(str.maketrans('', '', string.punctuation))
    
    # 5. Remove numbers
    text = re.sub(r'\d+', '', text)
    
    # 6. Tokenization
    tokens = text.split()
    
    # 7. Stopword removal & Lemmatization
    cleaned_tokens = []
    for token in tokens:
        if token not in STOP_WORDS and len(token) > 2:
            if LEMMATIZER:
                try:
                    token = LEMMATIZER.lemmatize(token)
                except Exception:
                    pass
            cleaned_tokens.append(token)
            
    return " ".join(cleaned_tokens)

def init_database():
    """Initializes SQLite database schema."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    if os.path.exists(SCHEMA_PATH):
        with open(SCHEMA_PATH, 'r') as f:
            cursor.executescript(f.read())
    conn.commit()
    conn.close()
    print("Database schema initialized successfully.")

def train_and_evaluate():
    print("Starting Machine Learning Training Pipeline...")
    ensure_dataset()
    init_database()

    df = pd.read_csv(MERGED_PATH)
    print(f"Loaded dataset with {len(df)} records.")

    # Combine title and text if available
    if 'title' in df.columns and 'text' in df.columns:
        df['combined_text'] = df['title'].fillna('') + " " + df['text'].fillna('')
    else:
        df['combined_text'] = df['text'].fillna('')

    print("Cleaning text data...")
    df['cleaned_text'] = df['combined_text'].apply(clean_text)

    X = df['cleaned_text']
    y = df['class']  # 1 for Real, 0 for Fake

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    print("Extracting features using TF-IDF Vectorizer...")
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)

    # Dictionary of algorithms to evaluate
    models = {
        "Logistic Regression": LogisticRegression(C=1.0, max_iter=1000, random_state=42),
        "Naive Bayes": MultinomialNB(alpha=0.5),
        "Support Vector Machine": LinearSVC(C=1.0, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42)
    }

    results = {}
    db_records = []

    print("\n--- Model Evaluation Results ---")
    for name, model in models.items():
        model.fit(X_train_tfidf, y_train)
        y_pred = model.predict(X_test_tfidf)

        acc = float(accuracy_score(y_test, y_pred))
        prec = float(precision_score(y_test, y_pred, zero_division=0))
        rec = float(recall_score(y_test, y_pred, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, zero_division=0))
        cm = confusion_matrix(y_test, y_pred)
        tn, fp, fn, tp = [int(val) for val in cm.ravel()]

        results[name] = {
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
            "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp}
        }

        print(f"Algorithm: {name}")
        print(f"  Accuracy : {acc * 100:.2f}%")
        print(f"  Precision: {prec * 100:.2f}%")
        print(f"  Recall   : {rec * 100:.2f}%")
        print(f"  F1 Score : {f1 * 100:.2f}%")
        print(f"  Confusion Matrix: TN={tn}, FP={fp}, FN={fn}, TP={tp}\n")

        db_records.append((name, round(acc, 4), round(prec, 4), round(rec, 4), round(f1, 4), tn, fp, fn, tp, 1 if name == "Logistic Regression" else 0))

    # Save best model (Logistic Regression primary requirement)
    lr_model = models["Logistic Regression"]
    joblib.dump(lr_model, os.path.join(MODEL_DIR, "model.joblib"))
    joblib.dump(vectorizer, os.path.join(MODEL_DIR, "vectorizer.joblib"))

    with open(os.path.join(MODEL_DIR, "model_metrics.json"), "w") as f:
        json.dump(results, f, indent=4)

    # Store into SQLite DB
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM model_experiments")
    cursor.executemany("""
        INSERT INTO model_experiments (algorithm, accuracy, precision_score, recall_score, f1_score, cm_tn, cm_fp, cm_fn, cm_tp, is_active)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, db_records)
    conn.commit()
    conn.close()

    print("Model training completed successfully!")
    print(f"Saved primary Logistic Regression model & TF-IDF Vectorizer to {MODEL_DIR}")

if __name__ == "__main__":
    train_and_evaluate()
