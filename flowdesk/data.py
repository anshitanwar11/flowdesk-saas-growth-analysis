"""Data loading and all dashboard calculations (no Streamlit code in here)."""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ALL = "All"

PLAN_ORDER = ["Starter", "Pro", "Business", "Enterprise"]
SIZE_ORDER = ["1-10", "11-50", "51-200", "201-1000", "1000+"]
SESSION_LABELS = ["Up to 7", "7 to 10", "10 to 15", "Over 15"]
GROUP_LABELS = ["Top 5%", "Next 15%", "Next 30%", "Bottom 50%"]
GROUP_EDGES = [0.0, 0.05, 0.20, 0.50, 1.0]


# ----------------------------------------------------------------- formatting
def half_up(x, nd=1):
    """Round half up, like Power BI / Excel (Python's round() is banker's rounding)."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return float("nan")
    q = Decimal(1).scaleb(-nd)
    return float(Decimal(repr(round(float(x), 10))).quantize(q, rounding=ROUND_HALF_UP))


def pct(x, nd=1):
    """0.388 -> '38.8%'"""
    v = half_up(x * 100, nd)
    return "-" if np.isnan(v) else f"{v:.{nd}f}%"


def pct_pts(x, nd=1):
    """38.8 -> '38.8%' (value already in percent points)"""
    v = half_up(x, nd)
    return "-" if np.isnan(v) else f"{v:.{nd}f}%"


def money_k(x):
    """779451 -> '$779K'"""
    v = half_up(x / 1000, 0)
    return "-" if np.isnan(v) else f"${v:,.0f}K"


def money(x, nd=0):
    v = half_up(x, nd)
    return "-" if np.isnan(v) else f"${v:,.{nd}f}"


def num1(x):
    v = half_up(x, 1)
    return "-" if np.isnan(v) else f"{v:.1f}"


def qlabel(ts):
    return f"Q{ts.quarter} {str(ts.year)[2:]}"


def qkey(ts):
    return ts.year * 10 + ts.quarter


# -------------------------------------------------------------------- loading
def load():
    acc = pd.read_csv(DATA_DIR / "accounts.csv.gz", parse_dates=["SIGNUP_DATE"])
    camp = pd.read_csv(DATA_DIR / "campaigns.csv.gz", parse_dates=["QUARTER_START"])
    subs = pd.read_csv(DATA_DIR / "subscriptions.csv.gz", parse_dates=["START_DATE", "END_DATE"])
    tick = pd.read_csv(DATA_DIR / "tickets.csv.gz")
    users = pd.read_csv(DATA_DIR / "users.csv.gz")

    acc["QUARTER"] = acc.SIGNUP_DATE.map(qlabel)
    acc["QKEY"] = acc.SIGNUP_DATE.map(qkey)
    camp["QUARTER"] = camp.QUARTER_START.map(qlabel)
    camp["QKEY"] = camp.QUARTER_START.map(qkey)
    subs["START_QUARTER"] = subs.START_DATE.map(qlabel)
    subs["START_QKEY"] = subs.START_DATE.map(qkey)

    # current plan (Active or Churned) of every paying account
    cur = subs[subs.STATUS.isin(["Active", "Churned"])]
    acct_plan = cur.drop_duplicates("ACCOUNT_ID").set_index("ACCOUNT_ID").PLAN
    acct_status = cur.drop_duplicates("ACCOUNT_ID").set_index("ACCOUNT_ID").STATUS
    users["PLAN"] = users.ACCOUNT_ID.map(acct_plan)
    tick = tick[tick.IS_FUTURE_DATED == 0].copy()          # drop tickets dated in the future
    tick["PLAN"] = tick.ACCOUNT_ID.map(acct_plan)

    # session bins: quartile edges of sessions per user across paying accounts (7, 10.2, 15)
    spu = users.groupby("ACCOUNT_ID").SESSIONS_30D.mean()
    edges = spu.reindex(acct_status.index).quantile([0.25, 0.5, 0.75]).tolist()

    return dict(accounts=acc, campaigns=camp, subs=subs, tickets=tick, users=users,
                acct_status=acct_status, session_edges=edges)


def filt(df, col, value):
    return df if value == ALL or value is None else df[df[col] == value]


def quarter_options(df, key_col, label_col):
    t = df[[key_col, label_col]].drop_duplicates().sort_values(key_col)
    return t[label_col].tolist()


def options(d):
    """Dropdown values for every slicer."""
    acc, camp, subs, users, tick = d["accounts"], d["campaigns"], d["subs"], d["users"], d["tickets"]
    return {
        "region": sorted(acc.REGION.unique()),
        "channel": sorted(acc.ACQUISITION_CHANNEL.unique()),
        "size": [s for s in SIZE_ORDER if s in set(acc.COMPANY_SIZE)],
        "signup_q": quarter_options(acc, "QKEY", "QUARTER"),
        "camp_q": quarter_options(camp, "QKEY", "QUARTER"),
        "sales": ["Yes", "No"],
        "plan": [p for p in PLAN_ORDER if p in set(subs.PLAN)],
        "billing": sorted(subs.BILLING_CYCLE.unique()),
        "status": ["Active", "Churned"],
        "start_q": quarter_options(subs[subs.STATUS.isin(["Active", "Churned"])], "START_QKEY", "START_QUARTER"),
        "role": sorted(users.ROLE.unique()),
        "device": sorted(users.DEVICE_TYPE.unique()),
        "category": sorted(tick.CATEGORY.unique()),
    }


# ----------------------------------------------------------------- dashboards
def _safe_mean(s):
    return float(s.mean()) if len(s) else float("nan")


def exec_dashboard(d, region=ALL, channel=ALL, size=ALL, quarter=ALL):
    a = d["accounts"]
    a = filt(a, "REGION", region)
    a = filt(a, "ACQUISITION_CHANNEL", channel)
    a = filt(a, "COMPANY_SIZE", size)
    a = filt(a, "QUARTER", quarter)
    s = d["subs"]
    s = s[s.ACCOUNT_ID.isin(a.ACCOUNT_ID) & s.STATUS.isin(["Active", "Churned"])]
    active = s[s.STATUS == "Active"]

    kpi = dict(trials=len(a), conv=_safe_mean(a.CONVERTED_TO_PAID), revenue=float(active.MRR_USD.sum()),
               churn=float((s.STATUS == "Churned").mean()) if len(s) else float("nan"))
    by_q = (a.groupby(["QKEY", "QUARTER"]).agg(trials=("ACCOUNT_ID", "size"), rate=("CONVERTED_TO_PAID", "mean"))
            .reset_index().sort_values("QKEY"))
    by_ch = a.groupby("ACQUISITION_CHANNEL").CONVERTED_TO_PAID.mean().sort_values(ascending=False)
    by_plan = active.groupby("PLAN").MRR_USD.sum().reindex(["Enterprise", "Business", "Pro", "Starter"]).dropna()
    return dict(kpi=kpi, by_quarter=by_q, by_channel=by_ch, by_plan=by_plan)


def acq_dashboard(d, quarter=ALL, channel=ALL, region=ALL, sales=ALL):
    c = filt(filt(d["campaigns"], "QUARTER", quarter), "CHANNEL", channel)
    a = d["accounts"]
    a = filt(filt(a, "QUARTER", quarter), "ACQUISITION_CHANNEL", channel)
    a = filt(a, "REGION", region)
    if sales != ALL:
        a = a[a.SALES_ASSISTED == (1 if sales == "Yes" else 0)]

    spend = float(c.SPEND_USD.sum())
    paying = int(a.CONVERTED_TO_PAID.sum())
    sa = a[a.SALES_ASSISTED == 1]
    kpi = dict(spend=spend, cost=spend / paying if paying else float("nan"),
               conv=_safe_mean(a.CONVERTED_TO_PAID), win=_safe_mean(sa.CONVERTED_TO_PAID))

    sp = c.groupby("CHANNEL").SPEND_USD.sum()
    pay = a.groupby("ACQUISITION_CHANNEL").CONVERTED_TO_PAID.sum()
    both = pd.concat([sp.rename("spend"), pay.rename("paying")], axis=1).dropna()
    both = both[both.paying > 0]
    cost = (both.spend / both.paying).sort_values()
    spend_by = sp.sort_values(ascending=False)
    ss = a.groupby("SALES_ASSISTED").CONVERTED_TO_PAID.mean()
    sales_rate = pd.Series({"Sales-assisted": ss.get(1, np.nan), "Self-serve": ss.get(0, np.nan)}).dropna()
    return dict(kpi=kpi, cost=cost, spend=spend_by, sales_rate=sales_rate)


def rev_dashboard(d, plan=ALL, billing=ALL, status=ALL, start_q=ALL):
    s = d["subs"]
    s = s[s.STATUS.isin(["Active", "Churned"])]
    s = filt(filt(filt(filt(s, "PLAN", plan), "BILLING_CYCLE", billing), "STATUS", status), "START_QUARTER", start_q)
    active, churned = s[s.STATUS == "Active"], s[s.STATUS == "Churned"]

    revenue = float(active.MRR_USD.sum())
    n_active = active.ACCOUNT_ID.nunique()
    kpi = dict(revenue=revenue, per_account=revenue / n_active if n_active else float("nan"),
               churn=len(churned) / len(s) if len(s) else float("nan"), lost=float(churned.MRR_USD.sum()))

    rate = (s.assign(ch=(s.STATUS == "Churned").astype(int))
            .groupby(["PLAN", "BILLING_CYCLE"]).ch.mean().unstack("BILLING_CYCLE")
            .reindex(PLAN_ORDER).dropna(how="all"))
    reasons = churned.CHURN_REASON.value_counts()

    acct = active.groupby("ACCOUNT_ID").MRR_USD.sum().sort_values(ascending=False)
    n, tot = len(acct), acct.sum()
    shares = []
    for lo, hi in zip(GROUP_EDGES[:-1], GROUP_EDGES[1:]):
        part = acct.iloc[int(n * lo):int(n * hi)].sum()
        shares.append(part / tot if tot else 0.0)
    groups = pd.Series(shares, index=GROUP_LABELS)
    return dict(kpi=kpi, churn_rate=rate, reasons=reasons, groups=groups, n_accounts=n)


def prod_dashboard(d, plan=ALL, role=ALL, device=ALL, category=ALL):
    u = filt(filt(filt(d["users"], "PLAN", plan), "ROLE", role), "DEVICE_TYPE", device)
    t = filt(filt(d["tickets"], "PLAN", plan), "CATEGORY", category)

    kpi = dict(activated=_safe_mean(u.ACTIVATED_7D), setup=_safe_mean(u.ONBOARDING_COMPLETED),
               csat=_safe_mean(t.CSAT_SCORE), fix=float(t.RESOLUTION_HOURS.median()) if len(t) else float("nan"))
    fix_by = t.groupby("CATEGORY").RESOLUTION_HOURS.median().sort_values(ascending=False)
    act_by = u.groupby("ROLE").ACTIVATED_7D.mean().sort_values(ascending=False)

    spu = u.groupby("ACCOUNT_ID").SESSIONS_30D.mean().rename("spu").to_frame()
    spu["status"] = spu.index.map(d["acct_status"])
    spu = spu.dropna(subset=["status"])
    e = d["session_edges"]
    spu["bin"] = pd.cut(spu.spu, [-np.inf] + list(e) + [np.inf], labels=SESSION_LABELS, right=True)
    churn_by = (spu.assign(ch=(spu.status == "Churned").astype(int)).groupby("bin", observed=True).ch.mean())
    return dict(kpi=kpi, fix_by=fix_by, act_by=act_by, churn_by=churn_by)


def monthly_mrr(d):
    """Monthly recurring revenue at the end of each month (all plan versions that were live)."""
    s = d["subs"]
    months = pd.period_range("2024-01", "2026-10", freq="M")
    out = []
    for m in months:
        end = m.to_timestamp(how="end")
        live = s[(s.START_DATE <= end) & (s.END_DATE.isna() | (s.END_DATE > end))]
        out.append(live.MRR_USD.sum())
    return pd.Series(out, index=months.astype(str))
