"""FlowDesk Business Overview: what kind of company FlowDesk is, its problems, teams and data."""
import streamlit as st

from .. import charts as C
from .. import data as D
from ..components import card, chart_title, html, icon, page_header

PROBLEMS = [
    ("1", "Trials do not become customers", "Many teams try FlowDesk but only some start paying.", "Turn more trials into paying customers"),
    ("2", "Marketing money is uneven", "Some channels cost far more for each new customer.", "Spend marketing money where it works best"),
    ("3", "Customers cancel their plans", "Some customers leave, mostly on monthly plans.", "Keep customers for longer"),
    ("4", "New users are slow to see value", "Many users do not finish setup or use key features early.", "Help new users reach value faster"),
    ("5", "Support is slow on some issues", "Bug and integration problems take the longest to fix.", "Make support faster, especially for bugs"),
    ("6", "Revenue relies on a few customers", "A few big accounts bring in most of the money.", "Grow revenue without relying on a few accounts"),
]
TEAMS = [("CEO and Leadership", "Growth overview"), ("Marketing", "Which channels pay off"), ("Sales", "Which trials will convert"),
         ("Product", "Setup and usage"), ("Customer Success", "Keeping customers"), ("Support", "Speed and satisfaction"),
         ("Finance", "Revenue health")]
TABLES = [("accounts", "Customer list", "accounts", "The companies that started a free trial, and whether they paid."),
          ("marketing_campaigns", "Marketing results", "campaigns", "Quarterly marketing spend and results for each channel."),
          ("subscriptions", "Paid plans", "subs", "Every paid plan a customer held, with its revenue and status."),
          ("support_tickets", "Help requests", "tickets", "Help requests, with how fast they were solved and how happy people were."),
          ("user_activity_30d", "Product use", "users", "How much each person used the product over one month."),
          ("users", "People", "users", "The people inside each customer company, with setup and activation progress.")]
STACK = ["Excel", "Snowflake", "Databricks", "GitHub", "Streamlit", "Power BI", "PPTX file"]


def render(d):
    page_header("FlowDesk Business Overview", "building", "overview")

    with card("card_ov_intro"):
        html('<div class="fd-label">What FlowDesk does</div>')
        html("<p style='font-size:1.08rem;margin:.2rem 0 .1rem 0'>FlowDesk is a <b>software company</b> that sells team "
             "collaboration software on a <b>monthly or yearly subscription</b>. A customer starts with a free trial, tries the "
             "product, and then chooses a paid plan. Marketing, sales, product, support and finance all play a part in keeping "
             "that customer.</p>"
             "<p class='fd-note' style='margin:.2rem 0 0 0'>Business function: Product and Growth Analytics (SaaS / Technology).</p>")
        steps = ["Marketing", "Free trial", "First use", "Paid plan", "Support", "Renew or leave"]
        html('<div class="fd-journey">' + '<span class="fd-arrow">&#9656;</span>'.join(
            f'<span class="fd-step{" alt" if i % 2 else ""}">{s}</span>' for i, s in enumerate(steps)) + "</div>")

    stats = [("6", "Data tables"), ("4", "Plans: Starter, Pro, Business, Enterprise"), ("8", "Marketing channels"), ("2024-26", "Years of data")]
    for col, (v, l) in zip(st.columns(4), stats):
        with col:
            html(f"<div class='fd-stat'><b>{v}</b><span>{l}</span></div>")

    subs = d["subs"]
    active = subs[subs.STATUS == "Active"]
    mrr = D.monthly_mrr(d)
    c1, c2 = st.columns([2, 1])
    with c1, card("card_ov_mrr"):
        chart_title("Monthly recurring revenue (MRR), Jan 2024 - Oct 2026")
        vals = (mrr / 1000).round(1).tolist()
        peak = mrr.idxmax()
        st.plotly_chart(C.mrr_area(mrr.index.tolist(), vals, f"Peak ${mrr.max() / 1000:,.1f}K ({peak})"),
                        key="ov_mrr", config={"displayModeBar": False})
    with c2, card("card_ov_now"):
        chart_title("FlowDesk today")
        cur = subs[subs.STATUS.isin(["Active", "Churned"])]
        rows = [("Monthly recurring revenue", D.money_k(active.MRR_USD.sum())),
                ("Active customers", f"{active.ACCOUNT_ID.nunique():,}"),
                ("Trials started (2024-25)", f"{len(d['accounts']):,}"),
                ("Trial to paid", D.pct(d["accounts"].CONVERTED_TO_PAID.mean())),
                ("Customer churn", D.pct((cur.STATUS == "Churned").mean())),
                ("MRR change since Jan 2026", D.pct(mrr.iloc[-1] / mrr["2026-01"] - 1))]
        html("<table class='fd-table'>" + "".join(f"<tr><td>{a}</td><td><b>{b}</b></td></tr>" for a, b in rows) + "</table>")

    html('<div class="fd-section">Six business problems we want to solve</div>')
    for row in (PROBLEMS[:3], PROBLEMS[3:]):
        for col, (n, t, desc, obj) in zip(st.columns(3), row):
            with col, card(f"card_ov_p{n}"):
                html(f"<span class='fd-pill'>P{n}</span><b style='font-family:Caladea,Cambria,Georgia,serif;font-size:1.12rem;color:#2A1458'> {t}</b>"
                     f"<p style='margin:.35rem 0 .3rem 0'>{desc}</p>"
                     f"<div class='fd-label'>Objective</div><div style='font-weight:700;color:#2A1458'>{obj}</div>")

    c1, c2 = st.columns(2)
    with c1, card("card_ov_teams"):
        chart_title("Teams and what they need")
        html("<table class='fd-table'><tr><th>Team</th><th>Need</th></tr>" +
             "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in TEAMS) + "</table>")
    with c2, card("card_ov_data"):
        chart_title("The data: six related tables")
        counts = {"accounts": len(d["accounts"]), "campaigns": len(d["campaigns"]), "subs": len(d["subs"]),
                  "tickets": None, "users": len(d["users"])}
        counts["tickets"] = 5664  # raw ticket rows (the app drops future-dated tickets in its calculations)
        html("<table class='fd-table'><tr><th>Table</th><th>Rows</th><th>What it tells us</th></tr>" +
             "".join(f"<tr><td>{name}</td><td>{counts[key]:,}</td><td>{desc}</td></tr>" for name, _, key, desc in TABLES) + "</table>")

    html('<div class="fd-label" style="margin-top:.3rem">Tools used</div>')
    html('<div class="fd-journey">' + '<span class="fd-arrow">&#9656;</span>'.join(f'<span class="fd-step">{s}</span>' for s in STACK) + "</div>")
