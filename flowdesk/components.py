"""Reusable UI pieces: icons, KPI cards, page headers, navigation buttons."""
import streamlit as st

from .icons import ICONS

# (key, title, icon) for the four dashboards that live inside the Insights page
DASHES = [
    ("exec", "Executive Overview", "chart"),
    ("acq", "Acquisition and Marketing", "bullhorn"),
    ("rev", "Revenue and Retention", "coins"),
    ("prod", "Product Usage and Support", "headset"),
]


def html(markup):
    """Render HTML. Lines are joined so Markdown never turns indented HTML into a code block."""
    text = "".join(line.strip() for line in markup.splitlines())
    st.markdown(text.replace("$", "&#36;"), unsafe_allow_html=True)    # "$" would start LaTeX math in Markdown


def icon(name):
    vb, path = ICONS[name]
    return f'<svg viewBox="{vb}" fill="currentColor" xmlns="http://www.w3.org/2000/svg"><path d="{path}"/></svg>'


# ------------------------------------------------------------------ navigation
def init_state():
    st.session_state.setdefault("page", "home")
    st.session_state.setdefault("dash", 0)


def go(page, dash=None):
    st.session_state["page"] = page
    if dash is not None:
        st.session_state["dash"] = dash


def nav_button(label, key, page, dash=None, mat_icon=None):
    kwargs = {"icon": mat_icon} if mat_icon else {}
    st.button(label, key=key, on_click=go, args=(page, dash), **kwargs)


def go_button(label, key, page, dash=None):
    st.button(label, key=key, on_click=go, args=(page, dash))


# --------------------------------------------------------------------- headers
def title_html(title, icon_name):
    return f'<div class="fd-title">{icon(icon_name)}<span>{title}</span></div>'


def page_header(title, icon_name, current):
    """Header used by Overview / Predict / Model: icon + title on the left, page buttons on the right."""
    pages = [("overview", "Business Overview"), ("insights", "Insights"), ("predict", "Predict"), ("model", "Model")]
    others = [p for p in pages if p[0] != current]
    cols = st.columns([3.2] + [1] * (len(others) + 1), vertical_alignment="center")
    with cols[0]:
        html(title_html(title, icon_name))
    with cols[1]:
        nav_button("Home", "nav_home", "home", mat_icon=":material/home:")
    for col, (pg, label) in zip(cols[2:], others):
        with col:
            nav_button(label, f"nav_{pg}", pg, dash=0 if pg == "insights" else None)


def dash_header(title, icon_name, idx):
    """Header of a dashboard: Home, Previous Page and Next Page buttons like in the Power BI pages."""
    last = idx == len(DASHES) - 1
    widths = [3.0, 1.0, 1.0] if last else [2.6, 1.0, 1.15, 1.0]
    cols = st.columns(widths, vertical_alignment="center")
    with cols[0]:
        html(title_html(title, icon_name))
    with cols[1]:
        nav_button("Home", "nav_home", "home", mat_icon=":material/home:")
    with cols[2]:
        if idx == 0:
            nav_button("Previous Page", "nav_prev", "home", mat_icon=":material/arrow_back:")
        else:
            nav_button("Previous Page", "nav_prev", "insights", idx - 1, mat_icon=":material/arrow_back:")
    if not last:
        with cols[3]:
            nav_button("Next Page", "nav_next", "insights", idx + 1, mat_icon=":material/arrow_forward:")


def sidebar_logo():
    with st.sidebar:
        html(f'<div class="fd-side-logo"><div class="sq">{icon("logo")}</div><b>FlowDesk</b></div>')


# ------------------------------------------------------------------------ KPIs
def kpi_row(items):
    """items: list of (label, value, icon_name). Icon circles alternate purple / pink like the dashboards."""
    cols = st.columns(len(items))
    for i, (col, (label, value, ic)) in enumerate(zip(cols, items)):
        with col:
            tone = "a" if i % 2 == 0 else "b"
            html(f'<div class="fd-kpi"><div class="fd-ico {tone}">{icon(ic)}</div>'
                 f'<div><div class="fd-kpi-label">{label}</div><div class="fd-kpi-val">{value}</div></div></div>')


def chart_title(text):
    html(f'<div class="fd-ct">{text}</div>')


def card(key):
    """A white chart card. Use as: with card('card_x'): ..."""
    return st.container(key=key)
