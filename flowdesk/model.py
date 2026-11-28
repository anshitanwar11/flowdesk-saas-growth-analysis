"""Trial-to-paid logistic regression, built exactly as in the 'Predictive Analysis' slides."""
import warnings

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score, roc_curve)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

warnings.filterwarnings("ignore")
SEED = 42

CAT_COLS = ["ACQUISITION_CHANNEL", "COMPANY_SIZE", "REGION", "TRIAL_PLAN"]
NUM_COLS = ["sessions_per_user", "active_days_per_user", "feature_breadth", "onboarding_completion",
            "users_in_account", "integration_connected", "teammates_invited", "creator_activated_7d",
            "SALES_ASSISTED"]
ALL_COLS = CAT_COLS + NUM_COLS

# The 13 inputs, in the order of the slide "Thirteen inputs describe each trial"
FEATURES = [
    ("Account", "Acquisition channel", "ACQUISITION_CHANNEL"),
    ("Account", "Company size", "COMPANY_SIZE"),
    ("Account", "Region", "REGION"),
    ("Account", "Trial plan", "TRIAL_PLAN"),
    ("Account", "Sales-assisted", "SALES_ASSISTED"),
    ("Trial behaviour", "Sessions per user", "sessions_per_user"),
    ("Trial behaviour", "Active days per user", "active_days_per_user"),
    ("Trial behaviour", "Feature breadth", "feature_breadth"),
    ("Trial behaviour", "Integration connected", "integration_connected"),
    ("Trial behaviour", "Teammates invited", "teammates_invited"),
    ("Trial behaviour", "Onboarding completion", "onboarding_completion"),
    ("Trial behaviour", "Users in account", "users_in_account"),
    ("Trial behaviour", "Creator activated in 7 days", "creator_activated_7d"),
]
LABELS = {col: label for _, label, col in FEATURES}

# Reference results from the analysis slides (versions that are not rebuilt live in the app)
MODEL_COMPARISON = [("Always guess no", 61.2), ("Profile only", 61.1), ("Early signals only", 66.6),
                    ("Final model", 74.3), ("Larger feature set", 74.8), ("Gradient boosting", 74.4)]


def account_features(d):
    """One row per account: 5 account inputs + 8 trial-behaviour inputs (usage averaged per account)."""
    acc, users = d["accounts"].set_index("ACCOUNT_ID"), d["users"]
    g = users.groupby("ACCOUNT_ID")
    f = pd.DataFrame({
        "sessions_per_user": g.SESSIONS_30D.mean(),
        "active_days_per_user": g.ACTIVE_DAYS_30D.mean(),
        "feature_breadth": g.FEATURE_BREADTH_COUNT.mean(),
        "onboarding_completion": g.ONBOARDING_COMPLETED.mean(),
        "users_in_account": g.size(),
        "integration_connected": (g.INTEGRATIONS_CONNECTED.sum() > 0).astype(int),
        "teammates_invited": (g.INVITES_SENT.sum() > 0).astype(int),
        "creator_activated_7d": users[users.IS_ACCOUNT_CREATOR == 1].groupby("ACCOUNT_ID").ACTIVATED_7D.max(),
    })
    X = acc[CAT_COLS + ["SALES_ASSISTED"]].join(f)[ALL_COLS]
    return X, acc.CONVERTED_TO_PAID


def _pipeline():
    ct = ColumnTransformer([("num", StandardScaler(), NUM_COLS),
                            ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_COLS)])
    return Pipeline([("prep", ct), ("clf", LogisticRegression(max_iter=2000))])


def _friendly(name):
    kind, col = name.split("__", 1)
    if kind == "num":
        return "Sales-assisted trial" if col == "SALES_ASSISTED" else LABELS.get(col, col)
    for c in CAT_COLS:
        if col.startswith(c + "_"):
            level = col[len(c) + 1:]
            return {"ACQUISITION_CHANNEL": "Channel: ", "COMPANY_SIZE": "Company size ", "REGION": "Region: ",
                    "TRIAL_PLAN": "Trial plan: "}[c] + level
    return col


def train(d):
    """Train the model and collect everything the Model and Predict pages need."""
    X, y = account_features(d)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
    pipe = _pipeline().fit(Xtr, ytr)
    proba = pipe.predict_proba(Xte)[:, 1]
    cv = cross_val_score(_pipeline(), X, y, cv=StratifiedKFold(5, shuffle=True, random_state=SEED))

    names = pipe.named_steps["prep"].get_feature_names_out()
    coefs = pd.Series(pipe.named_steps["clf"].coef_[0], index=[_friendly(n) for n in names])
    # contribution of every input to the logit, used to explain a single prediction
    T = pipe.named_steps["prep"].transform(Xtr)
    T = T.toarray() if hasattr(T, "toarray") else np.asarray(T)
    contrib = pd.DataFrame(T * pipe.named_steps["clf"].coef_[0], columns=names)
    group = {n: n.split("__", 1)[1] if n.startswith("num__") else
             next(c for c in CAT_COLS if n.split("__", 1)[1].startswith(c + "_")) for n in names}
    per_input = contrib.T.groupby(group).sum().T
    fpr, tpr, _ = roc_curve(yte, proba)
    return dict(pipe=pipe, X=X, y=y, Xtr=Xtr, Xte=Xte, ytr=ytr, yte=yte, proba=proba,
                train_acc=accuracy_score(ytr, pipe.predict(Xtr)), cv_acc=float(cv.mean()),
                test_acc=accuracy_score(yte, (proba >= 0.5).astype(int)),
                auc=roc_auc_score(yte, proba), fpr=fpr, tpr=tpr, coefs=coefs,
                baseline=per_input.mean(), n_train=len(Xtr), n_test=len(Xte),
                base_rate=float(y.mean()), n_paid=int(y.sum()), n_total=len(y))


def metrics_at(m, cutoff=0.5):
    """Confusion matrix and scores on the held-out test trials for a chosen cutoff."""
    yte, pred = m["yte"], (m["proba"] >= cutoff).astype(int)
    tn, fp, fn, tp = confusion_matrix(yte, pred).ravel()
    n = len(yte)
    return dict(tn=int(tn), fp=int(fp), fn=int(fn), tp=int(tp), n=n,
                accuracy=accuracy_score(yte, pred), precision=precision_score(yte, pred, zero_division=0),
                recall=recall_score(yte, pred), f1=f1_score(yte, pred),
                fp_rate=fp / (tn + fp), always_no=float((yte == 0).mean()))


def predict(m, row):
    """row: dict with the 13 inputs. Returns probability and the push of each input vs a typical trial."""
    df = pd.DataFrame([row])[ALL_COLS]
    p = float(m["pipe"].predict_proba(df)[0, 1])
    prep, clf = m["pipe"].named_steps["prep"], m["pipe"].named_steps["clf"]
    T = prep.transform(df)
    T = T.toarray() if hasattr(T, "toarray") else np.asarray(T)
    names = prep.get_feature_names_out()
    c = pd.Series(T[0] * clf.coef_[0], index=names)
    group = {n: n.split("__", 1)[1] if n.startswith("num__") else
             next(g for g in CAT_COLS if n.split("__", 1)[1].startswith(g + "_")) for n in names}
    push = c.groupby(group).sum() - m["baseline"]
    push.index = [LABELS[i] for i in push.index]
    return p, push.sort_values(key=abs, ascending=False)
