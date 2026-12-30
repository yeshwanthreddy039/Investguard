"""Cross-validated evaluation. Usage: python -m ml.evaluate data/ml/messages.csv [--folds 5]
Writes ml/reports/eval.json and eval.md. Numbers from synthetic demo data are marked as such."""
import argparse, json
from pathlib import Path

import numpy as np
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold, cross_val_predict

from ml.pipeline import build, load_csv, metadata

REPORTS = Path(__file__).parent / "reports"


def evaluate(path, folds=5, seed=7):
    texts, labels, rows = load_csv(path)
    y = np.array(labels)
    k = max(2, min(folds, int(np.bincount(y).min())))
    groups = [r["group"] for r in rows] if rows and rows[0].get("group") else None
    cv = StratifiedGroupKFold(n_splits=k, shuffle=True, random_state=seed) if groups else StratifiedKFold(n_splits=k, shuffle=True, random_state=seed)
    proba = cross_val_predict(build(), texts, y, cv=cv, groups=groups, method="predict_proba")[:, 1]
    pred = (proba >= 0.5).astype(int)
    m = {"folds": k, "precision": round(float(precision_score(y, pred)), 3), "recall": round(float(recall_score(y, pred)), 3),
         "f1": round(float(f1_score(y, pred)), 3), "roc_auc": round(float(roc_auc_score(y, proba)), 3),
         "confusion": confusion_matrix(y, pred).tolist(), "grouped_by_template": bool(groups), "by_language": {}}
    langs = np.array([r.get("lang") or "?" for r in rows])
    for lg in sorted(set(langs)):
        sel = langs == lg
        if len(set(y[sel])) == 2:
            m["by_language"][lg] = {"n": int(sel.sum()), "f1": round(float(f1_score(y[sel], pred[sel])), 3)}
    return metadata(path, len(texts), {r.get("source") or "unknown" for r in rows}, m, {r.get("lang") or "?" for r in rows})


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("data"); ap.add_argument("--folds", type=int, default=5); a = ap.parse_args()
    rep = evaluate(a.data, a.folds); REPORTS.mkdir(exist_ok=True)
    (REPORTS / "eval.json").write_text(json.dumps(rep, indent=2, ensure_ascii=False))
    m = rep["cv_metrics"]; warn = f"\n> **{rep['note']}**\n" if rep["synthetic_only"] else ""
    (REPORTS / "eval.md").write_text(
        f"# Classifier evaluation\n{warn}\nData: `{rep['data_file']}` ({rep['examples']} examples, sha256 {rep['data_sha256_16']}), "
        f"{m['folds']}-fold stratified cross-validation{' grouped by template' if m.get('grouped_by_template') else ''}. See benchmark.md for the comparison with the rules engine.\n\n| Precision | Recall | F1 | ROC-AUC |\n|---|---|---|---|\n"
        f"| {m['precision']} | {m['recall']} | {m['f1']} | {m['roc_auc']} |\n\nConfusion matrix (rows: true not-scam, scam; columns: predicted): {m['confusion']}\n")
    print(json.dumps(m)); print(rep["note"] or "")


if __name__ == "__main__":
    main()
