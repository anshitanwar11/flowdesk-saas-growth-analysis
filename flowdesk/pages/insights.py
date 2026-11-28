"""Insights page: the four Power BI dashboards rebuilt (Executive, Acquisition, Revenue, Product)."""
import streamlit as st

from .. import charts as C
from .. import data as D
from ..components import DASHES, card, chart_title, dash_header, kpi_row, sidebar_logo
from ..theme import LPINK, PINK, PUR

ALL = D.ALL
CFG = {"displayModeBar": False}


def _slicer(label, opts, key):
    return st.sidebar.selectbox(label, [ALL] + list(opts), key=key)


def render(d):
    idx = st.session_state.get("dash", 0)
    key, title, ic = DASHES[idx]
    sidebar_logo()
    opt = D.options(d)
    dash_header(title, ic, idx)
    {"exec": _exec, "acq": _acq, "rev": _rev, "prod": _prod}[key](d, opt)


def _plot(fig, key):
    st.plotly_chart(fig, key=key, config=CFG)


# ------------------------------------------------------------ Executive Overview
def _exec(d, opt):
    region = _slicer("REGION", opt["region"], "exec_region")
    channel = _slicer("CHANNEL", opt["channel"], "exec_channel")
    size = _slicer("COMPANY SIZE", opt["size"], "exec_size")
    quarter = _slicer("SIGNUP QUARTER", opt["signup_q"], "exec_quarter")
    r = D.exec_dashboard(d, region, channel, size, quarter)
    k = r["kpi"]
    kpi_row([("Trial Accounts", f"{k['trials']}", "users"), ("Trial to Paid %", D.pct(k["conv"]), "filter"),
             ("Active Revenue", D.money_k(k["revenue"]), "dollar"), ("Churn Rate", D.pct(k["churn"]), "userminus")])

    q = r["by_quarter"]
    with card("card_exec_1"):
        chart_title("Trials started and trial-to-paid rate by quarter")
        if len(q):
            _plot(C.combo(q.QUARTER.tolist(), q.trials.tolist(), (q.rate * 100).tolist(),
                          [D.pct(x) for x in q.rate], [str(t) for t in q.trials], height=300), "exec_c1")
    c1, c2 = st.columns(2)
    with c1, card("card_exec_2"):
        chart_title("Trial-to-paid rate by channel (%)")
        ch = r["by_channel"]
        if len(ch):
            vals = (ch * 100).tolist()
            _plot(C.hbar(ch.index.tolist(), vals, [D.pct(x) for x in ch], C.highlight(vals, 3, hi=LPINK),
                         height=300, show_axis=True, axis_ticks=[0, 10, 20, 30, 40, 50],
                         axis_text=["0%", "10%", "20%", "30%", "40%", "50%"], axis_max=53), "exec_c2")
    with c2, card("card_exec_3"):
        chart_title("Active revenue by plan")
        p = r["by_plan"]
        if len(p):
            tot = p.sum()
            texts = [f"{D.money_k(v)} ({D.half_up(v / tot * 100, 0):.0f}%)" for v in p]
            _plot(C.donut(p.index.tolist(), p.tolist(), texts, D.money_k(tot), height=300), "exec_c3")


# ------------------------------------------------------ Acquisition and Marketing
def _acq(d, opt):
    quarter = _slicer("QUARTER", opt["camp_q"], "acq_quarter")
    channel = _slicer("CHANNEL", opt["channel"], "acq_channel")
    region = _slicer("REGION", opt["region"], "acq_region")
    sales = _slicer("SALES ASSISTED", opt["sales"], "acq_sales")
    r = D.acq_dashboard(d, quarter, channel, region, sales)
    k = r["kpi"]
    spend = "-" if k["spend"] != k["spend"] else f"${k['spend'] / 1e6:.2f}M" if k["spend"] >= 1e6 else D.money_k(k["spend"])
    kpi_row([("Marketing Spend", spend, "bullhorn"), ("Cost per Paying Customer", D.money(k["cost"]), "bullseye"),
             ("Trial to Paid %", D.pct(k["conv"]), "filter"), ("Sales-Assisted Win Rate", D.pct(k["win"]), "handshake")])

    with card("card_acq_1"):
        chart_title("Cost per paying customer by channel (USD)")
        cost = r["cost"]
        if len(cost):
            vals = cost.tolist()
            _plot(C.column(cost.index.tolist(), vals, [D.money(v) for v in vals], C.highlight(vals, 3), height=300,
                           width=0.5), "acq_c1")
    c1, c2 = st.columns(2)
    with c1, card("card_acq_2"):
        chart_title("Spend by channel ($K)")
        sp = r["spend"]
        if len(sp):
            vals = sp.tolist()
            _plot(C.hbar(sp.index.tolist(), vals, [D.money_k(v) for v in vals], C.highlight(vals, 3), height=300), "acq_c2")
    with c2, card("card_acq_3"):
        chart_title("Trial-to-paid rate: sales help vs self-serve")
        sr = r["sales_rate"]
        if len(sr):
            vals = (sr * 100).tolist()
            colors = [PINK if n == "Sales-assisted" else PUR for n in sr.index]
            _plot(C.column(sr.index.tolist(), vals, [D.pct(x) for x in sr], colors, height=300, width=0.32), "acq_c3")


# -------------------------------------------------------- Revenue and Retention
def _rev(d, opt):
    plan = _slicer("PLAN", opt["plan"], "rev_plan")
    billing = _slicer("BILLING_CYCLE", opt["billing"], "rev_billing")
    status = _slicer("STATUS", opt["status"], "rev_status")
    start_q = _slicer("Start Quarter", opt["start_q"], "rev_start")
    r = D.rev_dashboard(d, plan, billing, status, start_q)
    k = r["kpi"]
    kpi_row([("Active Revenue", D.money_k(k["revenue"]), "dollar"), ("Revenue per Account", D.money(k["per_account"]), "coins"),
             ("Churn Rate", D.pct(k["churn"]), "userminus"), ("Revenue Lost to Churn", f"{D.half_up(k['lost'] / 1000, 0):.0f}K", "arrowdown")])

    with card("card_rev_1"):
        chart_title("Churn rate by plan and billing cycle(%)")
        cr = r["churn_rate"]
        if len(cr):
            series = []
            for name, colour in (("Monthly", PINK), ("Annual", PUR)):
                if name in cr.columns:
                    vals = (cr[name] * 100).fillna(0).tolist()
                    series.append((name, vals, [D.pct(v / 100) for v in vals], colour))
            _plot(C.grouped(cr.index.tolist(), series, height=300), "rev_c1")
    c1, c2 = st.columns(2)
    with c1, card("card_rev_2"):
        chart_title("Why customers leave (Customers)")
        re = r["reasons"]
        if len(re):
            vals = re.tolist()
            _plot(C.hbar(re.index.tolist(), vals, [str(v) for v in vals], C.highlight(vals, 2), height=300), "rev_c2")
    with c2, card("card_rev_3"):
        chart_title("Revenue by account group(%)")
        g = r["groups"]
        vals = (g * 100).tolist()
        _plot(C.column(g.index.tolist(), vals, [D.pct(x) for x in g], C.highlight(vals, 2), height=300, width=0.45), "rev_c3")


# ------------------------------------------------------- Product Usage and Support
def _prod(d, opt):
    plan = _slicer("Plan", opt["plan"], "prod_plan")
    role = _slicer("User Role", opt["role"], "prod_role")
    device = _slicer("Device Type", opt["device"], "prod_device")
    category = _slicer("Ticket Category", opt["category"], "prod_category")
    r = D.prod_dashboard(d, plan, role, device, category)
    k = r["kpi"]
    kpi_row([("Activated in 7 Days", D.pct(k["activated"]), "bolt"), ("Setup Completed", D.pct(k["setup"]), "clipcheck"),
             ("Avg Satisfaction", D.num1(k["csat"]), "smile"), ("Median Fix Time(Hours)", f"{D.half_up(k['fix'], 0):.0f}" if k["fix"] == k["fix"] else "-", "clock")])

    with card("card_prod_1"):
        chart_title("Median hours to fix a ticket, by issue type")
        fx = r["fix_by"]
        if len(fx):
            vals = fx.tolist()
            _plot(C.column(fx.index.tolist(), vals, [D.num1(v) for v in vals], C.highlight(vals, 2), height=300, width=0.5), "prod_c1")
    c1, c2 = st.columns(2)
    with c1, card("card_prod_2"):
        chart_title("Activated in 7 days, by user role (%)")
        ac = r["act_by"]
        if len(ac):
            vals = (ac * 100).tolist()
            _plot(C.column(ac.index.tolist(), vals, [D.pct(x) for x in ac], C.highlight(vals, 1, low=True), height=300, cat_serif=False,
                           width=0.4), "prod_c2")
    with c2, card("card_prod_3"):
        chart_title("Churn rate by sessions per user (%)")
        cb = r["churn_by"]
        if len(cb):
            vals = (cb * 100).tolist()
            _plot(C.column([str(x) for x in cb.index], vals, [D.pct(x) for x in cb], C.highlight(vals, 1), height=300, cat_serif=False,
                           width=0.4), "prod_c3")
