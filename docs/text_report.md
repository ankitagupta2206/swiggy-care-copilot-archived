# Ticket Text Classification Report (Part C)

## Summary Metrics
- **Model:** TF-IDF + Logistic Regression (`models/ticket_tfidf_v1.pkl`)
- **Accuracy:** `0.95` (support: `180`)
- **Macro-F1:** `0.95`
- **Weighted Avg F1:** `0.95`

## Per-Class Results
| Category | Precision | Recall | F1-Score | Support |
|----------|-----------|--------|----------|---------|
| app_or_account | 0.90 | 0.93 | 0.92 | 30 |
| food_quality | 1.00 | 0.93 | 0.97 | 30 |
| late_delivery | 0.94 | 0.97 | 0.95 | 30 |
| payment_failure | 0.94 | 1.00 | 0.97 | 30 |
| refund_status | 1.00 | 0.90 | 0.95 | 30 |
| wrong_or_missing_item | 0.94 | 0.97 | 0.95 | 30 |

## Confusion Matrix
```text
[[28  0  1  1  0  0]
 [ 1 28  0  0  0  1]
 [ 1  0 29  0  0  0]
 [ 0  0  0 30  0  0]
 [ 1  0  0  1 27  1]
 [ 0  0  1  0  0 29]]
