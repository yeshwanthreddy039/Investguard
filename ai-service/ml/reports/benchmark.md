# Benchmark on real SMS data

Data: `messages.csv` (sha256 9a93220f12e92d47), 7298 messages (4499 legitimate, 2799 spam or phishing) in 7146 template groups. Built by `python -m ml.fetch_data` from the UCI SMS Spam Collection and the NCSU SMS phishing release. All messages are in English.
Classifier numbers are 5-fold out-of-fold predictions grouped by template, so no message is scored by a model that saw it or its template. "Flagged" means a score of 25 or more (the caution band) for the rules, or a probability of 0.5 or more for the classifier.
## All data
| Method | Precision | Recall | F1 | False alarms on legitimate | ROC-AUC |
|---|---|---|---|---|---|
| Link baseline | 0.994 | 0.823 | 0.9 | 0.29% | 0.91 |
| Rules engine | 0.0 | 0.0 | 0.0 | 0.02% | 0.505 |
| Classifier | 0.993 | 0.984 | 0.989 | 0.42% | 0.998 |
| Rules + classifier (as deployed) | 0.0 | 0.0 | 0.0 | 0.02% | 0.981 |

## Share flagged, by subset

For the legitimate subset this is the false alarm rate; for the others it is the share of scams caught.

| Method | investment_phishing (n=37) | ncsu_sms_phishing (n=2161) | uci_ham (n=4499) | uci_spam (n=601) |
|---|---|---|---|---|
| Link baseline | 100.0% | 99.6% | 0.29% | 19.0% |
| Rules engine | 0.00% | 0.00% | 0.02% | 0.00% |
| Classifier | 100.0% | 99.8% | 0.42% | 93.2% |
| Rules + classifier (as deployed) | 0.00% | 0.00% | 0.02% | 0.00% |

## UCI collection alone (the classic benchmark)

| Method | Precision | Recall | F1 | False alarms |
|---|---|---|---|---|
| Classifier | 0.979 | 0.943 | 0.961 | 0.27% |
| Rules engine | 0.0 | 0.0 | 0.0 | 0.02% |
| Link baseline | 0.898 | 0.19 | 0.313 | 0.29% |

## Cross-source test

Classifier trained on the UCI collection only, then run on the 2198 phishing messages from the NCSU release, a different source and period: classifier caught 89.9%, rules engine 0.00%, link baseline 99.6%.

## How much should a confident classifier add?

Rules score plus a weight when the classifier probability is at or above a threshold, judged at the caution band.

| Threshold | Weight | Precision | Recall | False alarms |
|---|---|---|---|---|
| 0.8 | 10 | 0.0 | 0.0 | 0.02% |
| 0.8 | 15 | 0.969 | 0.011 | 0.02% |
| 0.8 | 25 | 0.998 | 0.965 | 0.13% |
| 0.9 | 10 | 0.0 | 0.0 | 0.02% |
| 0.9 | 15 | 0.968 | 0.011 | 0.02% |
| 0.9 | 25 | 0.998 | 0.932 | 0.11% |

## Domain-shift check (made-up examples, not a measurement)

The classifier trained on all the real data above, run on the 20 scam and 20 legitimate English examples we wrote ourselves for Indian investment, bank and broker messages:

| Method | Scams flagged | Legitimate flagged |
|---|---|---|
| Rules engine (score 25+) | 5 of 20 | 0 of 20 |
| Classifier (probability 0.5+) | 11 of 20 | 11 of 20 |
| Classifier, confident (0.8+) | 2 of 20 | 5 of 20 |

Legitimate examples the classifier was confident were scams: "Dividend of Rs 4 per share has been credited to your bank account."; "Your demat account annual maintenance charge has been debited."; "Thank you for visiting our branch. Rate our service from 1 to 5."; "Your new debit card has been dispatched to your registered address."; "Login alert: a new sign-in to your account from Chrome on Windows.".

Rule codes behind false alarms on legitimate messages: ACCOUNT_HANDLING (1).
