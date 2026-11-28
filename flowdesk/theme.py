"""Colours, fonts and the CSS that gives the app the same look as the Power BI dashboards."""

DARK = "#2A1458"      # dark purple: titles, dark panels
PUR = "#6F3FB3"       # main purple: bars, buttons, icon circles
PINK = "#D6538F"      # highlight pink on bars
LPINK = "#FF8FC2"     # light pink: KPI icon circles, soft highlights
MIDPUR = "#9575B8"    # grey purple (Pro slice of the donut)
TXT = "#2B1B33"
MUTED = "#6E5F80"
BORDER = "#D9CCEB"
TINT = "#EDE4FA"
BG = "#F5EFFC"

SERIF = "Caladea, Cambria, Georgia, serif"
SANS = "Lato, 'Segoe UI', Arial, sans-serif"

_WAVES = (
    "data:image/svg+xml;utf8,"
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 210 150' preserveAspectRatio='none'>"
    "<path d='M0 70 Q60 10 130 40 T210 20 L210 150 L0 150 Z' fill='%23F9C5DD' opacity='.85'/>"
    "<path d='M0 95 Q70 40 140 70 T210 55 L210 150 L0 150 Z' fill='%23D9C7F2'/>"
    "<path d='M0 125 Q60 90 120 110 T210 100 L210 150 L0 150 Z' fill='%236F3FB3' opacity='.9'/>"
    "</svg>"
)

BASE_CSS = f"""
@import url('https://fonts.googleapis.com/css2?family=Caladea:wght@400;700&family=Lato:wght@400;700;900&display=swap');
html, body, .stApp, [data-testid="stAppViewContainer"] {{ font-family: {SANS}; color: {TXT}; }}
.stApp {{ background: linear-gradient(135deg,#F8F4FE 0%,#EFE6FA 55%,#F7F1FD 100%); }}
header[data-testid="stHeader"] {{ background: transparent; height: 0; }}
[data-testid="stToolbar"], #MainMenu, footer, [data-testid="stDecoration"] {{ display: none !important; visibility: hidden; }}
.block-container {{ padding: 1.1rem 1.6rem 1.2rem 1.6rem !important; max-width: 100% !important; }}
[data-testid="stVerticalBlock"] {{ gap: .8rem; }}
h1,h2,h3,h4 {{ font-family: {SERIF}; color: {DARK}; }}

/* FIX for overlapping text: Streamlit pulls every Markdown/HTML block up by 1rem, so our blocks covered
   whatever came below them. We cancel that pull-up and give every block normal spacing instead. */
[data-testid="stMarkdownContainer"] {{ margin-bottom: 0 !important; }}
[data-testid="stMarkdownContainer"] p {{ margin-bottom: .4rem; }}
[data-testid="stHeaderActionElements"] {{ display: none !important; }}

/* ---------- header (icon + title) and buttons ---------- */
.fd-title {{ display:flex; align-items:center; gap:.9rem; }}
.fd-title svg {{ width:2.5rem; height:2.5rem; color:{PUR}; flex:none; }}
.fd-title span {{ font-family:{SANS}; font-weight:900; font-size:2.15rem; color:{DARK}; line-height:1.1; }}
[class*="st-key-nav_"], [class*="st-key-go_"] {{ width:100%; }}
[class*="st-key-nav_"] button {{ width:100%; height:2.9rem; border-radius:1.5rem; border:1px solid #E3D8F3; background:#fff;
    box-shadow:0 3px 10px rgba(111,63,179,.22); font-weight:700; color:{DARK}; transition:all .15s; }}
[class*="st-key-nav_"] button:hover {{ box-shadow:0 6px 16px rgba(111,63,179,.35); border-color:{PUR}; color:{PUR}; transform:translateY(-1px); }}
[class*="st-key-nav_home"] button {{ background:{PUR}; border-color:{PUR}; }}
[class*="st-key-nav_home"] button * {{ color:#fff !important; }}
[class*="st-key-nav_home"] button:hover {{ background:#5A2F99; }}
[class*="st-key-go_"] button {{ width:100%; height:2.7rem; border-radius:.7rem; background:{PUR}; border:none; font-weight:700;
    box-shadow:0 3px 10px rgba(111,63,179,.3); transition:all .15s; }}
[class*="st-key-go_"] button * {{ color:#fff !important; }}
[class*="st-key-go_"] button:hover {{ background:#5A2F99; transform:translateY(-1px); box-shadow:0 6px 16px rgba(111,63,179,.4); }}

[data-testid="stFormSubmitButton"] button {{ background:{PUR}; border:none; border-radius:.7rem; font-weight:700; padding:.4rem 1.6rem;
    box-shadow:0 3px 10px rgba(111,63,179,.3); }}
[data-testid="stFormSubmitButton"] button * {{ color:#fff !important; }}
[data-testid="stForm"] {{ border:none; padding:0; }}

/* ---------- white cards with a soft purple shadow ---------- */
[class*="st-key-card"] {{ background:#fff; border:1px solid #E6DDF3; border-radius:14px; padding:.8rem 1rem .6rem 1rem;
    box-shadow:0 4px 14px rgba(111,63,179,.15); transition:box-shadow .18s, transform .18s; gap:.3rem; }}
[class*="st-key-card"]:hover {{ box-shadow:0 8px 24px rgba(111,63,179,.26); transform:translateY(-1px); }}
.fd-ct {{ font-family:{SERIF}; font-weight:700; font-size:1.22rem; color:#1D1138; margin:0 0 .35rem 0; }}
.fd-sub {{ color:{MUTED}; font-size:.92rem; margin:-.1rem 0 .2rem 0; }}

/* ---------- KPI cards ---------- */
.fd-kpi {{ display:flex; align-items:center; gap:.85rem; background:#fff; border:1px solid #EADFF6; border-radius:14px;
    padding:.75rem .95rem; box-shadow:0 4px 14px rgba(111,63,179,.17); transition:all .18s; height:100%; }}
.fd-kpi:hover {{ box-shadow:0 8px 24px rgba(111,63,179,.28); transform:translateY(-2px); }}
.fd-ico {{ width:3.1rem; height:3.1rem; border-radius:50%; display:flex; align-items:center; justify-content:center; flex:none; color:#fff; }}
.fd-ico svg {{ width:1.4rem; height:1.4rem; }}
.fd-ico.a {{ background:{PUR}; }} .fd-ico.b {{ background:{LPINK}; }}
.fd-kpi-label {{ font-weight:900; font-size:.98rem; color:{DARK}; line-height:1.2; }}
.fd-kpi-val {{ font-family:{SERIF}; font-weight:700; font-size:1.75rem; color:{DARK}; line-height:1.15; }}

/* ---------- sidebar (slicers) ---------- */
section[data-testid="stSidebar"] {{ width:210px !important; min-width:210px !important; max-width:210px !important;
    background:linear-gradient(180deg,#F4EDFC 0%,#E6DAF6 100%); border-right:1px solid #DCCFF0; }}
section[data-testid="stSidebar"]::after {{ content:""; position:fixed; left:0; bottom:0; width:210px; height:150px; pointer-events:none;
    background:url("{_WAVES}") no-repeat bottom/100% 100%; }}
[data-testid="stSidebarHeader"], [data-testid="stSidebarCollapseButton"], [data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"] {{ display:none !important; }}
[data-testid="stSidebarUserContent"] {{ padding:0 .9rem 1rem .9rem !important; }}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div {{ gap:.2rem; }}
.fd-side-logo {{ display:flex; align-items:center; gap:.6rem; background:#fff; margin:0 -.9rem 1.6rem -.9rem; padding:.85rem .9rem; }}
.fd-side-logo .sq {{ width:2.4rem; height:2.4rem; border-radius:.6rem; background:{PUR}; color:#fff; display:flex; align-items:center; justify-content:center; }}
.fd-side-logo .sq svg {{ width:1.3rem; height:1.3rem; }}
.fd-side-logo b {{ font-family:{SERIF}; font-size:1.25rem; color:#3B1F6B; }}
section[data-testid="stSidebar"] label[data-testid="stWidgetLabel"] p {{ font-family:{SERIF}; font-weight:700; font-size:1.02rem; color:#3B1F6B; }}
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{ background:#fff; border:1px solid #BFB1D6; border-radius:3px; min-height:2.1rem;
    font-weight:700; font-size:.86rem; color:{DARK}; box-shadow:0 1px 3px rgba(111,63,179,.12); }}
section[data-testid="stSidebar"] [data-testid="stSelectbox"] {{ margin-bottom:.7rem; }}

/* ---------- misc blocks ---------- */
.fd-hero {{ position:relative; overflow:hidden; background:{DARK}; border-radius:20px; padding:1.6rem 2rem 1.8rem 2rem; color:#fff; }}
.fd-hero::after {{ content:""; position:absolute; right:-90px; bottom:-170px; width:430px; height:430px; border-radius:50%; background:{PUR}; opacity:.35; }}
.fd-hero > * {{ position:relative; z-index:1; }}
.fd-logo {{ display:flex; align-items:center; gap:.7rem; }}
.fd-logo .sq {{ width:3rem; height:3rem; border-radius:.8rem; background:{PUR}; color:#fff; display:flex; align-items:center; justify-content:center; }}
.fd-logo .sq svg {{ width:1.6rem; height:1.6rem; }}
.fd-logo b {{ font-family:{SERIF}; font-size:1.7rem; color:#fff; }}
.fd-eyebrow {{ letter-spacing:.3em; font-size:.8rem; font-weight:700; color:{LPINK}; text-transform:uppercase; margin-top:1.3rem; }}
.fd-h1 {{ display:flex; align-items:center; gap:1rem; font-family:{SERIF}; font-weight:700; font-size:2.9rem; line-height:1.1; color:#fff; margin:.5rem 0 .6rem 0; }}
.fd-h1 .circ {{ width:3.6rem; height:3.6rem; border-radius:50%; background:{LPINK}; color:{DARK}; display:flex; align-items:center; justify-content:center; flex:none; }}
.fd-h1 .circ svg {{ width:1.7rem; height:1.7rem; }}
.fd-lead {{ color:{BORDER}; font-size:1.12rem; max-width:44rem; }}
.fd-tiles {{ display:flex; gap:.8rem; margin-top:1.3rem; flex-wrap:wrap; }}
.fd-tile {{ background:rgba(255,255,255,.1); border:1px solid rgba(255,255,255,.18); border-radius:12px; padding:.6rem 1rem; min-width:8.5rem; }}
.fd-tile b {{ display:block; font-family:{SERIF}; font-size:1.7rem; color:#fff; }}
.fd-tile span {{ color:{BORDER}; font-size:.85rem; }}
.fd-navcard .circ {{ width:3.1rem; height:3.1rem; border-radius:50%; background:{PUR}; color:#fff; display:flex; align-items:center; justify-content:center; }}
.fd-navcard .circ svg {{ width:1.35rem; height:1.35rem; }}
.fd-navcard h4 {{ font-family:{SERIF}; font-size:1.25rem; margin:.6rem 0 .2rem 0; color:{DARK}; }}
.fd-navcard p {{ color:{TXT}; font-size:.95rem; line-height:1.4; margin:0 0 .6rem 0; min-height:2.9rem; }}
.fd-section {{ font-family:{SERIF}; font-weight:700; font-size:1.5rem; color:{DARK}; margin:.4rem 0 -.1rem 0; }}
.fd-label {{ letter-spacing:.2em; font-size:.78rem; font-weight:900; color:{PUR}; text-transform:uppercase; }}
.fd-pill {{ display:inline-block; background:{PUR}; color:#fff; font-weight:700; font-size:.78rem; border-radius:.5rem; padding:.1rem .55rem; margin-right:.3rem; }}
.fd-journey {{ display:flex; flex-wrap:wrap; align-items:center; gap:.5rem; }}
.fd-step {{ background:{PUR}; color:#fff; font-weight:700; border-radius:2rem; padding:.45rem 1.1rem; }}
.fd-step.alt {{ background:{DARK}; }} .fd-arrow {{ color:{PUR}; font-weight:900; }}
.fd-stat {{ background:#fff; border:1px solid #EADFF6; border-radius:14px; padding:.8rem 1rem; box-shadow:0 4px 14px rgba(111,63,179,.15); text-align:center; }}
.fd-stat b {{ display:block; font-family:{SERIF}; font-size:2.1rem; color:{PUR}; }}
.fd-stat span {{ color:{TXT}; font-size:.92rem; }}
.fd-prob {{ border-radius:14px; padding:.9rem 1.1rem; font-weight:700; font-size:1.1rem; }}
.fd-prob.yes {{ background:{TINT}; color:{DARK}; border:1px solid {PUR}; }}
.fd-prob.no {{ background:#FDE9F2; color:#7A1F4B; border:1px solid {PINK}; }}
.fd-note {{ color:{MUTED}; font-size:.9rem; }}
table.fd-table {{ width:100%; border-collapse:collapse; font-size:.95rem; }}
table.fd-table th {{ background:{PUR}; color:#fff; text-align:left; padding:.45rem .7rem; }}
table.fd-table td {{ padding:.42rem .7rem; border-bottom:1px solid #EFE7F8; }}
table.fd-table tr:nth-child(even) td {{ background:#FAF7FE; }}
.fd-cm {{ display:grid; grid-template-columns:7.5rem 1fr 1fr; gap:.5rem; align-items:stretch; font-size:.95rem; }}
.fd-cm .h {{ color:{MUTED}; font-weight:700; text-align:center; align-self:end; }}
.fd-cm .r {{ color:{MUTED}; font-weight:700; align-self:center; }}
.fd-cm .c {{ border-radius:12px; padding:1rem .8rem; text-align:center; color:#fff; }}
.fd-cm .c b {{ display:block; font-family:{SERIF}; font-size:2.4rem; line-height:1.1; }}
.fd-cm .ok {{ background:{PUR}; }} .fd-cm .bad {{ background:{PINK}; }}
"""

HIDE_SIDEBAR = 'section[data-testid="stSidebar"] { display: none !important; }'
