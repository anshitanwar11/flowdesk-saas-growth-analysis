"""Home page: logo, title, icon and navigation buttons to every page."""
import streamlit as st

from .. import data as D
from ..components import DASHES, card, go_button, html, icon


def render(d):
    acc, subs = d["accounts"], d["subs"]
    active = subs[subs.STATUS == "Active"]
    cur = subs[subs.STATUS.isin(["Active", "Churned"])]
    tiles = [(D.money_k(active.MRR_USD.sum()), "Active monthly revenue"),
             (f"{active.ACCOUNT_ID.nunique():,}", "Active customers"),
             (D.pct(acc.CONVERTED_TO_PAID.mean()), "Trial to paid"),
             (D.pct((cur.STATUS == "Churned").mean()), "Customer churn")]
    tiles_html = "".join(f"<div class='fd-tile'><b>{v}</b><span>{l}</span></div>" for v, l in tiles)
    html(f"""
    <div class="fd-hero">
      <div class="fd-logo"><div class="sq">{icon('logo')}</div><b>FlowDesk</b></div>
      <div class="fd-eyebrow">Business Analytics Project</div>
      <div class="fd-h1"><div class="circ">{icon('line')}</div><span>FlowDesk SaaS Growth Analysis</span></div>
      <div class="fd-lead">Turning subscription, usage and marketing data into growth, retention and risk decisions.</div>
      <div class="fd-tiles">{tiles_html}</div>
    </div>""")

    html('<div class="fd-section">Explore the app</div>')
    pages = [
        ("overview", "Business Overview", "building", "What FlowDesk does, the six business problems we want to solve and the data we use.", None),
        ("insights", "Insights", "chart", "Four interactive dashboards: executive, marketing, revenue and product.", 0),
        ("predict", "Predict", "bulb", "Enter the 13 trial inputs and see the chance that a trial becomes a paying customer.", None),
        ("model", "Model", "brain", "How the logistic regression was built and tested: confusion matrix, accuracy and ROC curve.", None),
    ]
    for col, (pg, title, ic, desc, dash) in zip(st.columns(4), pages):
        with col:
            with card(f"card_home_{pg}"):
                html(f'<div class="fd-navcard"><div class="circ">{icon(ic)}</div><h4>{title}</h4><p>{desc}</p></div>')
                go_button(f"Open {title}", f"go_{pg}", pg, dash)

    html('<div class="fd-section">Jump straight to a dashboard</div>')
    blurbs = ["Trials, conversion, revenue and churn at a glance.",
              "Marketing spend against paying customers by channel.",
              "Where revenue comes from, who leaves and why.",
              "Do new users reach value? Is support fast enough?"]
    for i, (col, (key, title, ic), blurb) in enumerate(zip(st.columns(4), DASHES, blurbs)):
        with col:
            with card(f"card_home_dash_{key}"):
                html(f'<div class="fd-navcard"><div class="circ">{icon(ic)}</div><h4>{title}</h4><p>{blurb}</p></div>')
                go_button("Open dashboard", f"go_dash_{key}", "insights", i)
