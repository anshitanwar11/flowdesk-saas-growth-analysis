"""FlowDesk SaaS Growth Analysis - run with:  streamlit run app.py"""
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="FlowDesk SaaS Growth Analysis", page_icon=str(ROOT / "assets" / "favicon.png"),
                   layout="wide", initial_sidebar_state="expanded")

from flowdesk import data as D                                   # noqa: E402
from flowdesk import model as M                                  # noqa: E402
from flowdesk.components import init_state                       # noqa: E402
from flowdesk.pages import home, insights, model_page, overview, predict   # noqa: E402
from flowdesk.theme import BASE_CSS, HIDE_SIDEBAR                # noqa: E402


@st.cache_data(show_spinner="Loading FlowDesk data...")
def get_data():
    return D.load()


@st.cache_resource(show_spinner="Training the model...")
def get_model():
    return M.train(get_data())


def login_gate():
    """Ask for a username and password (stored in .streamlit/secrets.toml, never in the code)."""
    if st.session_state.get("auth"):
        return
    try:
        user_ok, pass_ok = st.secrets["auth"]["username"], st.secrets["auth"]["password"]
    except Exception:
        st.error("No login is set up yet. Create the file .streamlit/secrets.toml with an [auth] section "
                 "(see secrets.toml.example in the same folder), then rerun the app.")
        st.stop()
    st.markdown("## FlowDesk login")
    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")
    if st.button("Log in"):
        if user == user_ok and pwd == pass_ok:
            st.session_state["auth"] = True
            st.rerun()
        else:
            st.error("Wrong username or password")
    st.stop()


init_state()
login_gate()
page = st.session_state["page"]
st.markdown(f"<style>{BASE_CSS}{'' if page == 'insights' else HIDE_SIDEBAR}</style>", unsafe_allow_html=True)

data = get_data()
if page == "home":
    home.render(data)
elif page == "overview":
    overview.render(data)
elif page == "insights":
    insights.render(data)
elif page == "predict":
    predict.render(data, get_model())
elif page == "model":
    model_page.render(data, get_model())
else:
    st.session_state["page"] = "home"
    st.rerun()
