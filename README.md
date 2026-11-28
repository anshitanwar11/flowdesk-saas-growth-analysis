# FlowDesk SaaS Growth Analysis (Streamlit app)

An interactive app built from the FlowDesk analysis project: business overview, four dashboards,
a trial-to-paid prediction page and the model page (logistic regression, 13 inputs).

## Run it in VS Code

```bash
# 1. open this folder in VS Code, then open a terminal (Ctrl + `)
python -m venv .venv
.venv\Scripts\activate          # Windows      (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt

# 2. start the app
streamlit run app.py
```

The app opens at http://localhost:8501. Python 3.10 or newer is recommended.

## Pages

| Page | What it shows |
|---|---|
| **Home** | FlowDesk logo, title, icon and buttons to every page and to each dashboard |
| **Business Overview** | What FlowDesk does, the six business problems, teams, data tables, MRR trend |
| **Insights** | Four dashboards with working slicers and Home / Previous / Next buttons: Executive Overview, Acquisition and Marketing, Revenue and Retention, Product Usage and Support |
| **Predict** | The 13 inputs from the slides; shows the chance that a trial becomes a paying customer and what pushes it up or down |
| **Model** | Target, why logistic regression, the 13 inputs, training code, accuracy (train / cross-validation / test), confusion matrix, precision / recall / F1, ROC curve, coefficients, model comparison, with a cutoff slider (50% = the slides) |

## Folder structure

```
app.py                  entry point (page routing, CSS)
requirements.txt
prepare_data.py         optional: rebuilds ./data from the six Excel files
.streamlit/config.toml  purple theme
assets/favicon.png
data/                   five small .csv.gz files (about 0.3 MB in total)
flowdesk/
  data.py               loading + every dashboard calculation
  model.py              the logistic regression (same recipe as the slides)
  charts.py             Plotly charts in the dashboard style
  components.py         KPI cards, headers, navigation buttons
  theme.py              colours and CSS
  icons.py              inline SVG icons (no internet needed for icons)
  pages/                home, overview, insights, predict, model_page
```

## Numbers you can check

The calculations reproduce the dashboards and slides: 4,900 trials, 38.8% trial-to-paid, $779K active revenue,
15.1% churn, $1.33M marketing spend, $700 per paying customer; model accuracy 74.6% (train),
74.3% (5-fold cross-validation), 75.2% (test), confusion matrix 527 / 73 / 170 / 210, precision 74.2%,
recall 55.3%, F1 63.3%, ROC-AUC 0.80.

## Put it on GitHub and publish it

1. Push this whole folder to a GitHub repository (it is small: no Excel files are needed).
2. Go to https://share.streamlit.io, choose the repository, branch `main` and main file `app.py`.

## Rebuild the data (only if the Excel files change)

```bash
pip install openpyxl
python prepare_data.py path/to/folder_with_the_six_xlsx_files
```

This also repairs the `COMPANY_SIZE` column, which Excel had turned into dates (1 Oct = "1-10", Nov 1950 = "11-50").

## Notes

- Fonts (Lato, Caladea) load from Google Fonts. Offline, the app falls back to Cambria / Georgia / Arial.
- Icons are Font Awesome Free (CC BY 4.0).
- Quarters on the Executive Overview chart are in time order, and the session groups and revenue groups are in logical order.
