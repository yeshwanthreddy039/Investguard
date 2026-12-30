# Classifier evaluation

Data: `messages.csv` (7298 examples, sha256 9a93220f12e92d47), 5-fold stratified cross-validation grouped by template. See benchmark.md for the comparison with the rules engine.

| Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|
| 0.993 | 0.984 | 0.989 | 0.998 |

Confusion matrix (rows: true not-scam, scam; columns: predicted): [[4480, 19], [45, 2754]]
