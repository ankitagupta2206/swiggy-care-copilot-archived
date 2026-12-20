import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV, StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

DROP_COLS = ["order_id", "customer_id", "order_date", "city", "membership_level", "distance_band", "refund_requested"]


def get_xy(df: pd.DataFrame):
    df = pd.get_dummies(df, columns=["segment"], prefix="seg", dtype=int)
    X = df.drop(columns=[c for c in DROP_COLS if c in df.columns]).astype(float)
    y = df["refund_requested"].astype(int)
    return X, y


def eval_model(name, model, X_test, y_test, thresh=0.5):
    proba = model.predict_proba(X_test)[:, 1]
    preds = (proba >= thresh).astype(int)
    return {
        "model": name,
        "precision": round(precision_score(y_test, preds, zero_division=0), 4),
        "recall": round(recall_score(y_test, preds, zero_division=0), 4),
        "f1": round(f1_score(y_test, preds, zero_division=0), 4),
        "roc_auc": round(roc_auc_score(y_test, proba), 4),
    }


def main():
    df = pd.read_csv("data/processed/orders_model.csv")
    X, y = get_xy(df)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print("Train class counts:", y_train.value_counts().to_dict())
    print("Test class counts:", y_test.value_counts().to_dict())
    print("Always-no-refund accuracy:", round((y_test == 0).mean(), 4))

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    lr = Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=1000, random_state=42))])
    rf = RandomForestClassifier(n_estimators=200, oob_score=True, random_state=42, n_jobs=-1)
    xgb = XGBClassifier(random_state=42, eval_metric="logloss", n_jobs=-1)

    for name, m in [("LogReg", lr), ("RF", rf), ("XGB", xgb)]:
        cv_scores = cross_val_score(m, X_train, y_train, cv=cv, scoring="roc_auc")
        m.fit(X_train, y_train)
        res = eval_model(name, m, X_test, y_test)
        print(f"{name}: test={res}, cv_auc={cv_scores.mean():.4f} +/- {cv_scores.std():.4f}")

    joblib.dump({"model": lr, "columns": list(X.columns)}, "models/model_v1.pkl")

    # Tuning
    rf_grid = GridSearchCV(
        RandomForestClassifier(random_state=42, oob_score=True, n_jobs=-1),
        param_grid={"n_estimators": [100, 200, 300], "max_depth": [5, 10, None]},
        cv=cv, scoring="roc_auc", n_jobs=-1,
    )
    rf_grid.fit(X_train, y_train)
    print("RF Grid best:", rf_grid.best_params_, "CV AUC:", round(rf_grid.best_score_, 4))

    xgb_rand = RandomizedSearchCV(
        XGBClassifier(random_state=42, eval_metric="logloss", n_jobs=-1),
        param_distributions={"n_estimators": [100, 200, 300], "max_depth": [3, 5, 7], "learning_rate": [0.03, 0.05, 0.1]},
        n_iter=6, cv=cv, scoring="roc_auc", random_state=42, n_jobs=-1,
    )
    xgb_rand.fit(X_train, y_train)
    print("XGB Rand best:", xgb_rand.best_params_, "CV AUC:", round(xgb_rand.best_score_, 4))

    champion = xgb_rand.best_estimator_ if xgb_rand.best_score_ >= rf_grid.best_score_ else rf_grid.best_estimator_
    joblib.dump({"model": champion, "columns": list(X.columns)}, "models/model_v2.pkl")

    # Cost threshold table
    proba = champion.predict_proba(X_test)[:, 1]
    print("\nThreshold | FP | FN | Precision | Recall | F1 | Total Cost (INR)")
    for t in [0.2, 0.3, 0.4, 0.5]:
        preds = (proba >= t).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_test, preds).ravel()
        cost = fp * 15 + fn * 120
        print(f"{t} | {fp} | {fn} | {precision_score(y_test, preds):.3f} | {recall_score(y_test, preds):.3f} | {f1_score(y_test, preds):.3f} | {cost}")


if __name__ == "__main__":
    main()