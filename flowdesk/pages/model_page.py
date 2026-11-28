"""Model page: how the logistic regression was built and tested (follows the Predictive Analysis slides)."""
import streamlit as st

from .. import charts as C
from .. import data as D
from .. import model as M
from ..components import card, chart_title, html, kpi_row, page_header
from ..theme import LPINK, MIDPUR, PINK, PUR

CFG = {"displayModeBar": False}

CODE = '''X, y = account_features(data)                      # 13 inputs, one row per account
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=42)  # 3,920 train / 980 test, same 38.8% rate

prep = ColumnTransformer([
    ("num", StandardScaler(), numeric_inputs),          # sessions, active days, feature breadth ...
    ("cat", OneHotEncoder(), ["ACQUISITION_CHANNEL", "COMPANY_SIZE", "REGION", "TRIAL_PLAN"])])
model = Pipeline([("prep", prep), ("clf", LogisticRegression(max_iter=2000))]).fit(X_train, y_train)

proba = model.predict_proba(X_test)[:, 1]               # chance of paying, 0% to 100%
predicted_payer = proba >= 0.50                          # the cutoff turns it into yes / no'''


def render(d, m):
    page_header("Model: Predicting trial-to-paid", "brain", "model")

    html('<div class="fd-section">Build the model</div>')
    c1, c2 = st.columns(2)
    with c1, card("card_md_target"):
        chart_title("We predict whether a trial will become a paying customer")
        paid, total = m["n_paid"], m["n_total"]
        st.plotly_chart(C.column(["Became paying", "Did not pay"], [paid, total - paid],
                                 [f"{paid:,}", f"{total - paid:,}"], [PUR, PINK], height=250, width=0.4), key="md_target", config=CFG)
        html(f"<p><b>{D.pct(m['base_rate'])}</b> of trials became paying customers ({paid:,} of {total:,}). Each trial is labelled "
             "1 (became paying) or 0 (did not pay). The model gives every new trial a probability of paying, from 0% to 100%.</p>")
    with c2, card("card_md_why"):
        chart_title("Logistic regression fits a yes or no outcome")
        html("<table class='fd-table'><tr><th>Linear regression</th><th>Logistic regression</th></tr>"
             "<tr><td>Predicts a plain number</td><td>Outputs a probability, 0% to 100%</td></tr>"
             "<tr><td>Can output below 0% or above 100%</td><td>A cutoff turns it into yes or no</td></tr>"
             "<tr><td>No direct yes or no answer</td><td>Supports confusion matrix and ROC curve</td></tr>"
             "<tr><td>No confusion matrix or ROC curve</td><td>Coefficients show what drives the result</td></tr></table>"
             "<p class='fd-note' style='margin-top:.5rem'>Our target is yes or no, so we need a probability. Only logistic regression "
             "gives the confusion matrix, precision, recall and ROC curve we report.</p>")

    c1, c2 = st.columns([1, 1.15])
    with c1, card("card_md_inputs"):
        chart_title("Thirteen inputs describe each trial")
        rows = "".join(f"<tr><td><span class='fd-pill'>{g}</span></td><td>{lbl}</td></tr>" for g, lbl, _ in M.FEATURES)
        html(f"<table class='fd-table'><tr><th>Group</th><th>Input</th></tr>{rows}</table>"
             "<p class='fd-note' style='margin-top:.5rem'>Target: converted_to_paid (1 = became paying). Usage is averaged per account. "
             "Customer industry and extra count columns were left out: they added no accuracy.</p>")
    with c2, card("card_md_code"):
        chart_title("How the model is trained")
        st.code(CODE, language="python")
        html(f"<p class='fd-note'>{m['n_train']:,} accounts (80%) trained the model. {m['n_test']:,} (20%) were held back for testing. "
             "Both parts kept the same conversion rate.</p>")

    html('<div class="fd-section">Test the model</div>')
    cutoff = st.slider("Cutoff: predict 'will pay' when the probability is at least", 0.10, 0.90, 0.50, 0.05, key="md_cutoff",
                       help="The slides use a 50% cutoff. A lower 40% cutoff finds more payers but with more false alarms.")
    r = M.metrics_at(m, cutoff)
    kpi_row([("Accuracy", D.pct(r["accuracy"]), "bullseye"), ("Precision", D.pct(r["precision"]), "filter"),
             ("Recall", D.pct(r["recall"]), "users"), ("ROC-AUC", f"{m['auc']:.2f}", "line")])

    c1, c2 = st.columns(2)
    with c1, card("card_md_acc"):
        chart_title("The model performs the same on unseen data (accuracy %)")
        vals = [m["train_acc"] * 100, m["cv_acc"] * 100, m["test_acc"] * 100]
        st.plotly_chart(C.column(["Training data", "Cross-validation (5 folds)", "Test data"], vals, [D.pct(v / 100) for v in vals],
                                 [PUR, PUR, PINK], height=260, width=0.4), key="md_acc", config=CFG)
        html("<p class='fd-note'>Training, 5-fold cross-validation and test accuracy are all within one point, so the model is not overfitted.</p>")
    with c2, card("card_md_cm"):
        chart_title(f"The model got {r['tn'] + r['tp']} of {r['n']} unseen trials right")
        n = r["n"]
        cell = lambda v, kind, txt: f'<div class="c {kind}"><b>{v}</b>{txt} | {D.pct(v / n)} of trials</div>'
        html('<div class="fd-cm"><div></div><div class="h">Predicted: will not pay</div><div class="h">Predicted: will pay</div>'
             f'<div class="r">Actual: did not pay</div>{cell(r["tn"], "ok", "Correct")}{cell(r["fp"], "bad", "False alarm")}'
             f'<div class="r">Actual: paid</div>{cell(r["fn"], "bad", "Missed payer")}{cell(r["tp"], "ok", "Correct")}</div>'
             "<p class='fd-note' style='margin-top:.6rem'>Purple = correct prediction. Pink = wrong prediction. "
             f"When it predicts a payer it is right {D.pct(r['precision'], 0)} of the time, but it finds {D.pct(r['recall'], 0)} of the real payers.</p>")

    c1, c2 = st.columns(2)
    with c1, card("card_md_metrics"):
        chart_title(f"Accuracy is {D.pct(r['accuracy'])}, against {D.pct(r['always_no'])} for always guessing")
        names = ["Always guess no", "Accuracy", "Precision", "Recall", "F1 score"]
        vals = [r["always_no"] * 100, r["accuracy"] * 100, r["precision"] * 100, r["recall"] * 100, r["f1"] * 100]
        st.plotly_chart(C.column(names, vals, [D.pct(v / 100) for v in vals], [MIDPUR, PINK, PUR, PUR, PUR], height=270, width=0.45,
                                 cat_serif=False), key="md_metrics", config=CFG)
        html(f"<p class='fd-note'>Test results on {n} unseen trials. F1 score {D.pct(r['f1'])}. ROC-AUC {m['auc']:.2f}.</p>")
    with c2, card("card_md_roc"):
        chart_title(f"ROC-AUC of {m['auc']:.2f} shows clear predictive power")
        st.plotly_chart(C.roc(m["fpr"].tolist(), m["tpr"].tolist(), m["auc"], point=(r["fp_rate"], r["recall"]), height=270),
                        key="md_roc", config=CFG)
        html(f"<p class='fd-note'>At this cutoff the model finds {D.pct(r['recall'], 0)} of payers with {D.pct(r['fp_rate'], 0)} false alarms. "
             "The curve sits well above the diagonal, which is random guessing.</p>")

    c1, c2 = st.columns(2)
    with c1, card("card_md_coef"):
        chart_title("Product usage is the strongest driver")
        co = m["coefs"].reindex(m["coefs"].abs().sort_values(ascending=False).index).head(8)
        st.plotly_chart(C.drivers(co.index.tolist(), co.round(3).tolist(), height=300), key="md_coef", config=CFG)
        html("<p class='fd-note'>Largest model coefficients. Positive pushes toward paying, negative away. "
             "Sessions and active days overlap, so read them together.</p>")
    with c2, card("card_md_cmp"):
        chart_title("More complex models did not improve accuracy")
        names = [a for a, _ in M.MODEL_COMPARISON]
        vals = [b for _, b in M.MODEL_COMPARISON]
        cols = [MIDPUR if n_ == "Always guess no" else PINK if n_ == "Final model" else PUR for n_ in names]
        st.plotly_chart(C.column(names, vals, [f"{v:.1f}%" for v in vals], cols, height=300, width=0.5, cat_serif=False),
                        key="md_cmp", config=CFG)
        html("<p class='fd-note'>Cross-validated accuracy of each model version, as reported in the analysis. Account profile alone (61.1%) "
             "did no better than guessing. Adding usage lifted it to 74.3%, and a larger feature set or gradient boosting gave no real gain, "
             "so we kept the simple model.</p>")
