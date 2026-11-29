# 🎣 Phishing URL Classifier

A machine-learning project in Python that learns to tell **phishing URLs** from **legitimate ones**. It turns each URL into 21 numeric features, trains two models (Logistic Regression and Random Forest), compares them, and explains each prediction in plain English.

## 🚀 Live Demo

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ghost080864/python-phishing-url-classifier/blob/main/demo.ipynb)

Click the badge to train the model and test URLs in your browser with **Google Colab**. No installation needed.

## Features
- **Feature engineering** (`features.py`): URL, host and path length, dots, hyphens, digits in the host, subdomain count, `@` trick, raw IP address, HTTPS, URL shorteners, risky domain endings, pressure words (login, verify, kyc...), brand misuse, punycode, host entropy, unusual ports
- **Two models compared**: Logistic Regression and Random Forest
- **Evaluation**: accuracy, precision, recall, F1 and a confusion matrix on a held-out 20% test set
- **Explainable output**: shows why a URL looks suspicious
- Feature-importance chart
- Train on **your own dataset** with `python train.py --data my.csv`

## Results (on the included synthetic dataset)
| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Logistic Regression | 0.978 | 0.981 | 0.973 | 0.977 |
| Random Forest | **0.981** | 0.982 | 0.980 | 0.981 |

Random Forest confusion matrix: 590 true negatives, 11 false positives (safe URLs flagged), 12 false negatives (phishing missed), 587 true positives.

![Feature importance](feature_importance.png)

## ⚠️ Important honesty note
The dataset (`data/urls.csv`, 6,000 URLs) is **synthetic**: `generate_data.py` creates URLs from patterns, with some noise and hard cases. These scores show the pipeline works, but they **do not** predict performance on real phishing URLs. For real-world accuracy, train on a public dataset such as one from PhishTank or Kaggle (CSV with columns `url,label`, where 1 = phishing) using `python train.py --data your_file.csv`.

## How to run
```bash
pip install -r requirements.txt
python generate_data.py        # creates data/urls.csv (optional, already included)
python train.py                # trains, evaluates, saves model.joblib
python predict.py https://github.com http://paypa1-secure-login.top/verify
```

## Example output
```
http://paypa1-secure-login.top/verify/account
  -> PHISHING (phishing probability 96%)
     - uses a risky domain ending
     - contains several pressure words (login, verify, ...)
     - does not use HTTPS

https://github.com/ghost080864
  -> legitimate (phishing probability 7%)
```

## Project structure
```
python-phishing-url-classifier/
├── features.py          # URL -> 21 numeric features
├── generate_data.py     # builds the synthetic dataset
├── train.py             # trains, compares and saves models
├── predict.py           # classifies URLs and explains the result
├── data/urls.csv        # synthetic dataset
├── demo.ipynb           # Colab live demo
└── requirements.txt
```

## What I learned / lessons
- My first version flagged `github.com/<username>` as phishing, because digits in the **path** were a shortcut in the synthetic data. Restricting the digit features to the **host** and adding realistic legitimate paths (IDs, usernames) fixed it. This shows why you must test a model on realistic examples, not only on accuracy numbers.
- HTTPS is not a safety signal: phishing sites use it too, so the model treats it as one weak feature.

## Limitations
- Lexical features only: it never visits the page, checks WHOIS age, or uses blocklists
- Synthetic training data (see the note above)
- Attackers can adapt to avoid known patterns

## Ideas to extend
- Train on a real dataset and compare results
- Add WHOIS domain age and DNS features
- Try XGBoost, cross-validation and hyperparameter tuning
- Wrap it in a small web API or connect it to the [Phishing Link Checker](https://github.com/ghost080864/phishing-link-checker)

## Author
[@ghost080864](https://github.com/ghost080864)
