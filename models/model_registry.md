# Model Registry

| Version | Artifact | Model Type | Selection Metric | Key Metrics | Threshold | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `seg` | `models/segmenter.pkl` | K-Means (`K=3`) | Silhouette `0.7000` | Inertia `465.91` | N/A | Active |
| `v1` | `models/model_v1.pkl` | Logistic Regression (baseline) | CV AUC `0.7636` | Test ROC AUC `0.7901`, F1 `0.3429` | `0.5` | Archived |
| `v2` | `models/model_v2.pkl` | XGBoost (tuned: `n_estimators=100`, `max_depth=3`, `lr=0.05`) | CV AUC `0.7678` | Cost `INR 6570`, F1 `0.402` | `0.2` | Champion |