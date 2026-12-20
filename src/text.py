import math
import re
from collections import Counter
import joblib
import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


def clean_text(s: str) -> str:
    s = s.lower()
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"@\w+", "", s)
    s = re.sub(r"#\w+", "", s)
    s = re.sub(r"order\s*#?ord\d+", "", s)
    s = re.sub(r"[^a-z\s]", " ", s)
    return " ".join(s.split())


def preprocess(s: str) -> str:
    tokens = clean_text(s).split()
    tokens = [t for t in tokens if t not in ENGLISH_STOP_WORDS]
    # Simple suffix stripping; swap for NLTK PorterStemmer/WordNetLemmatizer if preferred
    return " ".join(tokens)


def tfidf_manual(corpus: list[str], doc_index: int, term: str) -> float:
    docs = [d.split() for d in corpus]
    doc = docs[doc_index]
    tf = doc.count(term) / len(doc) if doc else 0.0
    df = sum(1 for d in docs if term in d)
    idf = math.log(len(docs) / df) if df > 0 else 0.0
    return tf * idf


def train_tfidf_classifier():
    df = pd.read_csv("data/raw/tickets.csv")
    df["clean"] = df["ticket_text"].apply(preprocess)
    X_train, X_test, y_train, y_test = train_test_split(
        df["clean"], df["category"], test_size=0.2, random_state=42, stratify=df["category"]
    )
    pipe = Pipeline([
        ("tfidf", TfidfVectorizer()),
        ("clf", LogisticRegression(max_iter=1000, random_state=42)),
    ])
    pipe.fit(X_train, y_train)
    preds = pipe.predict(X_test)
    print("Macro-F1:", round(f1_score(y_test, preds, average="macro"), 4))
    print(classification_report(y_test, preds))
    print(confusion_matrix(y_test, preds))
    joblib.dump(pipe, "models/ticket_tfidf_v1.pkl")


def classify_ticket(text: str) -> tuple[str, float]:
    pipe = joblib.load("models/ticket_tfidf_v1.pkl")
    cleaned = preprocess(text)
    probs = pipe.predict_proba([cleaned])[0]
    idx = int(probs.argmax())
    return str(pipe.classes_[idx]), float(probs[idx])


if __name__ == "__main__":
    train_tfidf_classifier()