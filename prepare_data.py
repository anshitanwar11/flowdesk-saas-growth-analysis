"""
Rebuild the small data files in ./data from the six clean Excel files.

You only need this if the raw data changes. The app itself reads ./data/*.csv.gz,
so the Excel files do NOT need to be in the repository.

    pip install pandas openpyxl
    python prepare_data.py path/to/folder_with_the_six_xlsx_files
"""
import sys
import datetime as dt
from pathlib import Path
import pandas as pd

src = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
out = Path(__file__).parent / "data"
out.mkdir(exist_ok=True)


def read(name):
    return pd.read_excel(src / f"{name}.xlsx")


def fix_company_size(v):
    # Excel turned the text "1-10" and "11-50" into dates (1 Oct and Nov 1950). Turn them back.
    if isinstance(v, (dt.datetime, pd.Timestamp)):
        return "1-10" if v.year == 2026 else "11-50"
    return str(v)


accounts = read("ACCOUNTS")
accounts["COMPANY_SIZE"] = accounts["COMPANY_SIZE"].map(fix_company_size)
accounts = accounts[["ACCOUNT_ID", "SIGNUP_DATE", "ACQUISITION_CHANNEL", "CAMPAIGN_ID", "COMPANY_SIZE",
                     "REGION", "TRIAL_PLAN", "SALES_ASSISTED", "CONVERTED_TO_PAID"]]

campaigns = read("MARKETING_CAMPAIGNS")[["CAMPAIGN_ID", "CHANNEL", "QUARTER_START", "SPEND_USD", "CLICKS", "LEADS"]]

subs = read("SUBSCRIPTIONS")[["SUBSCRIPTION_ID", "ACCOUNT_ID", "PLAN", "BILLING_CYCLE", "SEATS", "MRR_USD",
                              "START_DATE", "END_DATE", "STATUS", "CHURN_REASON"]]

tickets = read("SUPPORT_TICKETS")[["TICKET_ID", "ACCOUNT_ID", "CATEGORY", "PRIORITY", "FIRST_RESPONSE_HOURS",
                                   "RESOLUTION_HOURS", "ESCALATED", "CSAT_SCORE", "IS_FUTURE_DATED"]]

users = read("USERS")
activity = read("USER_ACTIVITY_30D")
users = users.merge(activity, on="USER_ID", how="left")[[
    "USER_ID", "ACCOUNT_ID", "ROLE", "IS_ACCOUNT_CREATOR", "DEVICE_TYPE", "ONBOARDING_COMPLETED",
    "ACTIVATED_7D", "SESSIONS_30D", "ACTIVE_DAYS_30D", "FEATURE_BREADTH_COUNT",
    "INTEGRATIONS_CONNECTED", "INVITES_SENT"]]

for name, df in [("accounts", accounts), ("campaigns", campaigns), ("subscriptions", subs),
                 ("tickets", tickets), ("users", users)]:
    df.to_csv(out / f"{name}.csv.gz", index=False, compression="gzip")
    print(f"{name:14s} {len(df):6d} rows  ->  {(out / f'{name}.csv.gz').stat().st_size / 1024:.0f} KB")
