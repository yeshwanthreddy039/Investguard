"""Compares four ways of flagging a message on the real data built by ml.fetch_data:

  link baseline   flags any message that contains a link (a deliberately dumb check, to show how easy the data is)
  rules           InvestGuard's rules engine alone (score of 25 or more = "caution" or worse)
  model           the TF-IDF + logistic regression classifier alone (probability of 0.5 or more)
  combined        the service as it runs: rules plus MODEL_HIGH evidence when the model is confident

Model numbers are out-of-fold: each message is scored by a model that never saw it or any message from its
template group. Usage: python -m ml.benchmark [data/ml/messages.csv]
Writes ml/reports/benchmark.json and ml/reports/benchmark.md."""
from __future__ import annotations

import argparse, json, sys
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import analyzer  # noqa: E402
from app.analyzer import AnalysisInput, analyze  # noqa: E402
from ml.pipeline import build, data_hash, load_csv, normalize  # noqa: E402

REPORTS = Path(__file__).parent / "reports"
CAUTION = 25


def oof_proba(texts, y, groups, folds=5, seed=7):
    """Out-of-fold probabilities, keeping each template group inside one fold."""
    cv = StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=seed) if groups is not None else StratifiedKFold(folds, shuffle=True, random_state=seed)
    out = np.zeros(len(texts))
    t = np.array(texts, dtype=object)
    for tr, te in cv.split(t, y, groups):
        out[te] = build().fit(list(t[tr]), y[tr]).predict_proba(list(t[te]))[:, 1]
    return out


def rule_scores(texts, probs=None):
    return np.array([analyze(AnalysisInput(text=t, language="en", model_probability=None if probs is None else float(p)))["score"]
                     for t, p in zip(texts, probs if probs is not None else [None] * len(texts))])


def metrics(y, pred, score=None):
    tp = int(((pred == 1) & (y == 1)).sum()); fp = int(((pred == 1) & (y == 0)).sum())
    fn = int(((pred == 0) & (y == 1)).sum()); tn = int(((pred == 0) & (y == 0)).sum())
    p = tp / (tp + fp) if tp + fp else 0.0; r = tp / (tp + fn) if tp + fn else 0.0
    m = {"precision": round(p, 3), "recall": round(r, 3), "f1": round(2 * p * r / (p + r), 3) if p + r else 0.0,
         "false_positive_rate": round(fp / (fp + tn), 4) if fp + tn else None, "confusion": [[tn, fp], [fn, tp]]}
    if score is not None and len(set(y)) == 2:
        m["roc_auc"] = round(float(roc_auc_score(y, score)), 3)
    return m


def flag_rates(pred, subsets):
    """Share of each subset that a method flags: for scam subsets this is recall, for legitimate ones the false alarm rate."""
    return {s: {"n": int((subsets == s).sum()), "flagged": round(float(pred[subsets == s].mean()), 4)} for s in sorted(set(subsets))}


def run(path):
    texts, labels, rows = load_csv(path)
    y = np.array(labels)
    subsets = np.array([r.get("subset") or r.get("source") or "?" for r in rows])
    subsets = np.array([s if not (s == "uci_sms_spam") else ("uci_ham" if lab == 0 else "uci_spam") for s, lab in zip(subsets, y)])
    groups = np.array([r["group"] for r in rows]) if rows and rows[0].get("group") else None
    sources = np.array([r.get("source") or "?" for r in rows])

    proba = oof_proba(texts, y, groups)
    rules = rule_scores(texts)
    combined = rule_scores(texts, proba)
    link = np.array([int("<url>" in normalize(t)) for t in texts])

    methods = {
        "link_baseline": (link, link),
        "rules": ((rules >= CAUTION).astype(int), rules),
        "model": ((proba >= 0.5).astype(int), proba),
        "combined": ((combined >= CAUTION).astype(int), combined),
    }
    report = {
        "data_file": Path(path).name, "data_sha256_16": data_hash(path), "examples": len(texts),
        "class_counts": {"legitimate": int((y == 0).sum()), "scam_or_spam": int((y == 1).sum())},
        "template_groups": int(len(set(groups))) if groups is not None else None,
        "model_high_threshold": analyzer.MODEL_HIGH_THRESHOLD, "caution_score": CAUTION,
        "all_data": {}, "by_subset": {}, "uci_only": {}, "cross_source": {}, "model_weight_sweep": [],
    }
    for name, (pred, score) in methods.items():
        report["all_data"][name] = metrics(y, pred, score)
        report["by_subset"][name] = flag_rates(pred, subsets)

    # The classic benchmark: the UCI collection alone (one source, both classes), for comparison with published work.
    uci = sources == "uci_sms_spam"
    tu, yu = [t for t, k in zip(texts, uci) if k], y[uci]
    pu = oof_proba(tu, yu, groups[uci] if groups is not None else None)
    report["uci_only"] = {"model": metrics(yu, (pu >= 0.5).astype(int), pu),
                          "rules": metrics(yu, (rules[uci] >= CAUTION).astype(int), rules[uci]),
                          "link_baseline": metrics(yu, link[uci], link[uci])}

    # Cross-source: train on the 2011 UCI collection only, then score the 2022-23 phishing gateway messages it never saw.
    model = build().fit(tu, yu)
    ncsu = ~uci
    pn = model.predict_proba([t for t, k in zip(texts, ncsu) if k])[:, 1]
    report["cross_source"] = {"train": "uci_sms_spam", "test": "ncsu_sms_phishing", "n": int(ncsu.sum()),
                              "model_recall": round(float((pn >= 0.5).mean()), 3),
                              "rules_recall": round(float((rules[ncsu] >= CAUTION).mean()), 3),
                              "link_baseline_recall": round(float(link[ncsu].mean()), 3)}

    # How much should a confident model add to the score? Each row: what would happen at the caution band.
    rule_msg = np.array([min(50, s) for s in rules])  # text-only messages: the message module is the only one with points
    for thr in (0.8, 0.9):
        for w in (10, 15, 25):
            s = np.minimum(50, rule_msg + np.where(proba >= thr, w, 0))
            m = metrics(y, (s >= CAUTION).astype(int))
            report["model_weight_sweep"].append({"threshold": thr, "weight": w, "precision": m["precision"], "recall": m["recall"],
                                                 "false_positive_rate": m["false_positive_rate"]})
    # Domain-shift check: the full model on the 40 English examples we wrote ourselves for Indian investment, bank and
    # broker messages. They are made up, so this is a warning sign, not a measurement.
    demo = Path(__file__).resolve().parent.parent / "data" / "ml" / "demo_messages.csv"
    if demo.exists():
        dt, dy, drows = load_csv(demo)
        keep = [i for i, r in enumerate(drows) if r.get("lang") == "en"]
        dt = [dt[i] for i in keep]; dy = np.array([dy[i] for i in keep])
        full = build().fit(texts, y)
        dp = full.predict_proba(dt)[:, 1]; dr = rule_scores(dt)
        probe = {"note": "Made-up examples written by the project team; not real data and not a measurement.", "n_scam": int(dy.sum()), "n_legitimate": int((dy == 0).sum())}
        for name, flagged in (("rules", dr >= CAUTION), ("model", dp >= 0.5), ("model_confident", dp >= analyzer.MODEL_HIGH_THRESHOLD)):
            probe[name] = {"scams_flagged": int(flagged[dy == 1].sum()), "legitimate_flagged": int(flagged[dy == 0].sum())}
        probe["legitimate_examples_model_flags_confidently"] = [t for t, p, lab in zip(dt, dp, dy) if lab == 0 and p >= analyzer.MODEL_HIGH_THRESHOLD]
        report["domain_shift_probe"] = probe
    report["rules_codes_on_legitimate"] = Counter(e["code"] for t in np.array(texts, dtype=object)[(y == 0) & (rules >= CAUTION)]
                                                  for e in analyze(AnalysisInput(text=t))["evidence"] if e.get("weight")).most_common(8)
    return report


def table(rows, cols):
    head = "| " + " | ".join(c for c, _ in cols) + " |\n|" + "---|" * len(cols) + "\n"
    return head + "".join("| " + " | ".join(str(f(r)) for _, f in cols) + " |\n" for r in rows)


def write_md(rep):
    a, s, u, c = rep["all_data"], rep["by_subset"], rep["uci_only"], rep["cross_source"]
    names = {"link_baseline": "Link baseline", "rules": "Rules engine", "model": "Classifier", "combined": "Rules + classifier (as deployed)"}
    pct = lambda v: f"{v * 100:.2f}%" if v < 0.01 else f"{v * 100:.1f}%"
    md = [f"# Benchmark on real SMS data\n\nData: `{rep['data_file']}` (sha256 {rep['data_sha256_16']}), {rep['examples']} messages "
          f"({rep['class_counts']['legitimate']} legitimate, {rep['class_counts']['scam_or_spam']} spam or phishing) in {rep['template_groups']} template groups. "
          "Built by `python -m ml.fetch_data` from the UCI SMS Spam Collection and the NCSU SMS phishing release. All messages are in English.\n",
          "Classifier numbers are 5-fold out-of-fold predictions grouped by template, so no message is scored by a model that saw it or its template. "
          f"\"Flagged\" means a score of {rep['caution_score']} or more (the caution band) for the rules, or a probability of 0.5 or more for the classifier.\n",
          "## All data\n", table([{"n": k, **v} for k, v in a.items()], [("Method", lambda r: names[r["n"]]), ("Precision", lambda r: r["precision"]), ("Recall", lambda r: r["recall"]),
                                  ("F1", lambda r: r["f1"]), ("False alarms on legitimate", lambda r: pct(r["false_positive_rate"])), ("ROC-AUC", lambda r: r.get("roc_auc", "–"))]),
          "\n## Share flagged, by subset\n\nFor the legitimate subset this is the false alarm rate; for the others it is the share of scams caught.\n\n",
          table([{"n": k, **v} for k, v in s.items()], [("Method", lambda r: names[r["n"]])] + [(f"{sub} (n={s['rules'][sub]['n']})", (lambda sub: lambda r: pct(r[sub]["flagged"]))(sub)) for sub in s["rules"]]),
          "\n## UCI collection alone (the classic benchmark)\n\n", table([{"n": k, **v} for k, v in u.items()], [("Method", lambda r: names[r["n"]]), ("Precision", lambda r: r["precision"]), ("Recall", lambda r: r["recall"]), ("F1", lambda r: r["f1"]), ("False alarms", lambda r: pct(r["false_positive_rate"]))]),
          f"\n## Cross-source test\n\nClassifier trained on the UCI collection only, then run on the {c['n']} phishing messages from the NCSU release, a different source and period: "
          f"classifier caught {pct(c['model_recall'])}, rules engine {pct(c['rules_recall'])}, link baseline {pct(c['link_baseline_recall'])}.\n",
          "\n## How much should a confident classifier add?\n\nRules score plus a weight when the classifier probability is at or above a threshold, judged at the caution band.\n\n",
          table(rep["model_weight_sweep"], [("Threshold", lambda r: r["threshold"]), ("Weight", lambda r: r["weight"]), ("Precision", lambda r: r["precision"]), ("Recall", lambda r: r["recall"]), ("False alarms", lambda r: pct(r["false_positive_rate"]))]),
          (lambda d: "" if not d else f"\n## Domain-shift check (made-up examples, not a measurement)\n\nThe classifier trained on all the real data above, run on the {d['n_scam']} scam and {d['n_legitimate']} legitimate English examples we wrote ourselves "
           "for Indian investment, bank and broker messages:\n\n" + table([{"n": k, **d[k]} for k in ("rules", "model", "model_confident")],
           [("Method", lambda r: {"rules": "Rules engine (score 25+)", "model": "Classifier (probability 0.5+)", "model_confident": f"Classifier, confident ({rep['model_high_threshold']}+)"}[r["n"]]),
            ("Scams flagged", lambda r: f"{r['scams_flagged']} of {d['n_scam']}"), ("Legitimate flagged", lambda r: f"{r['legitimate_flagged']} of {d['n_legitimate']}")]) +
           "\nLegitimate examples the classifier was confident were scams: " + "; ".join(f"\"{t}\"" for t in d["legitimate_examples_model_flags_confidently"]) + ".\n")(rep.get("domain_shift_probe")),
          "\nRule codes behind false alarms on legitimate messages: " + (", ".join(f"{k} ({n})" for k, n in rep["rules_codes_on_legitimate"]) or "none") + ".\n"]
    return "".join(md)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("data", nargs="?", default=str(Path(__file__).resolve().parent.parent / "data/ml/messages.csv")); a = ap.parse_args()
    rep = run(a.data); REPORTS.mkdir(exist_ok=True)
    (REPORTS / "benchmark.json").write_text(json.dumps(rep, indent=2))
    (REPORTS / "benchmark.md").write_text(write_md(rep))
    print(write_md(rep))


if __name__ == "__main__":
    main()
