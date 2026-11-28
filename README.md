# FlowDesk SaaS Growth Analysis

An interactive analytics app that turns FlowDesk's subscription, usage, marketing and support data into decisions on growth, retention and risk.

FlowDesk is a software company that sells team collaboration software on monthly or yearly subscriptions. A customer starts with a free trial, tries the product, and then chooses a paid plan. This project analyses that journey end to end and predicts which trials are most likely to become paying customers.

## Business Problems

| # | Problem | Objective |
|---|---|---|
| P1 | Trials do not become customers | Turn more trials into paying customers |
| P2 | Marketing money is uneven | Spend marketing budget where it works best |
| P3 | Customers cancel their plans | Keep customers for longer |
| P4 | New users are slow to see value | Help new users reach value faster |
| P5 | Support is slow on some issues | Make support faster, especially for bugs |
| P6 | Revenue relies on a few customers | Grow revenue without relying on a few accounts |

## Application Overview

| Page | Description |
|---|---|
| **Home** | Entry page with navigation to every section and dashboard |
| **Business Overview** | Company background, business problems, stakeholders, data model and monthly recurring revenue (MRR) trend |
| **Insights** | Four interactive dashboards with slicers and page navigation |
| **Predict** | Scores a free trial from 13 inputs and explains what pushes the result up or down |
| **Model** | Model build, evaluation and diagnostics with an adjustable decision cutoff |

### Dashboards

| Dashboard | Focus | Slicers |
|---|---|---|
| **Executive Overview** | Trials, trial-to-paid rate, active revenue and churn by quarter, channel and plan | Region, Channel, Company Size, Signup Quarter |
| **Acquisition and Marketing** | Marketing spend, cost per paying customer and the effect of sales assistance | Quarter, Channel, Region, Sales Assisted |
| **Revenue and Retention** | Churn by plan and billing cycle, reasons for leaving and revenue concentration | Plan, Billing Cycle, Status, Start Quarter |
| **Product Usage and Support** | Activation, setup completion, satisfaction, ticket fix times and churn by usage | Plan, User Role, Device Type, Ticket Category |

## Predictive Model

**Objective:** predict whether a free trial becomes a paying customer (`converted_to_paid`).

**Algorithm:** logistic regression. It outputs a probability and supports a confusion matrix, precision, recall and ROC analysis.

**Inputs (13):**

| Group | Inputs |
|---|---|
| Account | Acquisition channel, company size, region, trial plan, sales-assisted |
| Trial behaviour | Sessions per user, active days per user, feature breadth, integration connected, teammates invited, onboarding completion, users in account, creator activated in 7 days |

**Method:** stratified 80/20 train/test split (3,920 / 980 accounts, `random_state=42`), numeric inputs standardised, categorical inputs one-hot encoded, five-fold cross-validation.

**Results:**

| Metric | Value |
|---|---|
| Accuracy, training | 74.6% |
| Accuracy, 5-fold cross-validation | 74.3% |
| Accuracy, test | 75.2% |
| Precision | 74.2% |
| Recall | 55.3% |
| F1 score | 63.3% |
| ROC-AUC | 0.80 |

Confusion matrix on 980 unseen trials (50% cutoff):

| | Predicted: will not pay | Predicted: will pay |
|---|---|---|
| **Actual: did not pay** | 527 | 73 |
| **Actual: paid** | 170 | 210 |

## Key Findings

- 4,900 trials were started; 38.8% became paying customers.
- Active monthly revenue is $779K, with a customer churn rate of 15.1%.
- Marketing spend totals $1.33M, or $700 per paying customer.
- Product usage is the strongest driver of conversion in the model.

## Data

Six clean tables are used: `ACCOUNTS`, `MARKETING_CAMPAIGNS`, `SUBSCRIPTIONS`, `SUPPORT_TICKETS`, `USER_ACTIVITY_30D` and `USERS`.

| Table | Rows | Description |
|---|---|---|
| Accounts | 4,900 | Companies that started a free trial and whether they paid |
| Marketing campaigns | 64 | Quarterly spend and results by channel |
| Subscriptions | 2,315 | Paid plans with revenue, billing cycle and status |
| Support tickets | 5,664 | Help requests with resolution time and satisfaction |
| Users and user activity | 16,953 | People in each account and their 30-day product use |

The app reads compact compressed files from `data/`. Dates in the company size field that Excel had converted are restored during data preparation.

## Tech Stack

Python, Streamlit, Pandas, NumPy, Plotly, scikit-learn

## Project Structure

```
app.py                      Application entry point (routing, login, styling)
requirements.txt            Python dependencies
prepare_data.py             Rebuilds ./data from the source Excel files
.streamlit/config.toml      Theme configuration
assets/                     Favicon
data/                       Compressed data files
flowdesk/
  data.py                   Data loading and dashboard calculations
  model.py                  Logistic regression pipeline and metrics
  charts.py                 Plotly chart definitions
  components.py             KPI cards, headers and navigation
  theme.py                  Colours and CSS
  icons.py                  Inline SVG icons
  pages/                    home, overview, insights, predict, model_page
```

## Getting Started

**Requirements:** Python 3.10 or newer.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (macOS / Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```

The app is served at `http://localhost:8501`.

### Configuration

Access is protected by a username and password stored outside the code. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and set your own values:

```toml
[auth]
username = "anshi"
password = "anshi@123"
```

`secrets.toml` is excluded from version control.
