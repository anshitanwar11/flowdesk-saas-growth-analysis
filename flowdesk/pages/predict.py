"""Predict page: enter the 13 inputs from the slides and get the chance that a trial becomes a paying customer."""
import streamlit as st

from .. import charts as C
from .. import data as D
from .. import model as M
from ..components import card, chart_title, html, page_header


def _mode(series):
    return series.mode().iloc[0]


def render(d, m):
    page_header("Predict: Will this trial pay?", "bulb", "predict")
    X = m["X"]
    acc = d["accounts"]
    left, right = st.columns([1.3, 1])

    with left, card("card_pr_form"):
        chart_title("Describe the trial (13 inputs)")
        with st.form("predict_form"):
            html('<div class="fd-label">Account</div>')
            a1, a2 = st.columns(2)
            channel = a1.selectbox("Acquisition channel", sorted(acc.ACQUISITION_CHANNEL.unique()),
                                   index=sorted(acc.ACQUISITION_CHANNEL.unique()).index(_mode(acc.ACQUISITION_CHANNEL)))
            size = a2.selectbox("Company size", [s for s in D.SIZE_ORDER if s in set(acc.COMPANY_SIZE)], index=0)
            region = a1.selectbox("Region", sorted(acc.REGION.unique()),
                                  index=sorted(acc.REGION.unique()).index(_mode(acc.REGION)))
            plan = a2.selectbox("Trial plan", sorted(acc.TRIAL_PLAN.unique()))
            sales = a1.radio("Sales-assisted", ["No", "Yes"], horizontal=True)

            html('<div class="fd-label" style="margin-top:.6rem">Trial behaviour</div>')
            b1, b2 = st.columns(2)
            sessions = b1.slider("Sessions per user", 0.0, 60.0, float(round(X.sessions_per_user.median() * 2) / 2), 0.5)
            days = b2.slider("Active days per user", 0.0, 30.0, float(round(X.active_days_per_user.median() * 2) / 2), 0.5)
            breadth = b1.slider("Feature breadth", 1.0, 10.0, float(round(X.feature_breadth.median(), 1)), 0.1)
            onboarding = b2.slider("Onboarding completion (%)", 0, 100, int(round(X.onboarding_completion.median() * 20) * 5), 5)
            users_n = b1.number_input("Users in account", min_value=1, max_value=50, value=int(X.users_in_account.median()), step=1)
            integ = b2.radio("Integration connected", ["No", "Yes"], index=int(X.integration_connected.median()), horizontal=True)
            invited = b1.radio("Teammates invited", ["No", "Yes"], index=int(X.teammates_invited.median()), horizontal=True)
            creator = b2.radio("Creator activated in 7 days", ["No", "Yes"], index=int(X.creator_activated_7d.median()), horizontal=True)
            st.form_submit_button("Predict")

    row = dict(ACQUISITION_CHANNEL=channel, COMPANY_SIZE=size, REGION=region, TRIAL_PLAN=plan,
               SALES_ASSISTED=int(sales == "Yes"), sessions_per_user=sessions, active_days_per_user=days,
               feature_breadth=breadth, onboarding_completion=onboarding / 100, users_in_account=int(users_n),
               integration_connected=int(integ == "Yes"), teammates_invited=int(invited == "Yes"),
               creator_activated_7d=int(creator == "Yes"))
    prob, push = M.predict(m, row)

    with right:
        with card("card_pr_result"):
            chart_title("Chance this trial becomes a paying customer")
            cutoff = st.slider("Decision cutoff (%)", 30, 70, 50, 5, key="pr_cutoff") / 100
            st.plotly_chart(C.gauge(prob * 100, cutoff * 100), key="pr_gauge", config={"displayModeBar": False})
            if prob >= cutoff:
                html(f'<div class="fd-prob yes">Likely to pay: {D.pct(prob)} chance, above the {D.pct(cutoff, 0)} cutoff.</div>')
            else:
                html(f'<div class="fd-prob no">Unlikely to pay: {D.pct(prob)} chance, below the {D.pct(cutoff, 0)} cutoff.</div>')
            r = M.metrics_at(m, cutoff)
            html(f"<p class='fd-note' style='margin-top:.5rem'>At a {D.pct(cutoff, 0)} cutoff the model finds {D.pct(r['recall'], 0)} of real payers "
                 f"and is right {D.pct(r['precision'], 0)} of the time when it predicts a payer. Accuracy on 980 unseen trials: {D.pct(r['accuracy'])}.</p>")
        with card("card_pr_drivers"):
            chart_title("What pushes this trial up or down")
            top = push.head(8)
            st.plotly_chart(C.drivers(top.index.tolist(), top.round(2).tolist(), height=300), key="pr_drivers",
                            config={"displayModeBar": False})
            html("<p class='fd-note'>Compared with a typical trial. Purple pushes toward paying, pink pushes away "
                 "(in model log-odds units).</p>")
