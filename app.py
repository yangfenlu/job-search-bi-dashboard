"""
Job Search BI + AI Dashboard
------------------------------
Layer 1 (BI): deterministic KPIs, charts, and rule-based effectiveness tables
built from a cleaned personal job-application dataset.

Layer 2 (AI): a Gemini-powered natural-language layer on top of Layer 1's
already-computed statistics — an "AI Strategy Summary" and a multi-turn,
boxed chat window "Ask AI about your data" with real conversation memory.

Layout note: st.chat_input always renders pinned to the bottom of the
viewport (Streamlit's built-in behavior). To avoid other content sitting
awkwardly between the chat box and the input, the AI Layer is the LAST
section on the main page, and "View filtered data" now lives in the
sidebar as a button that opens a modal (st.dialog) instead of an inline
expander at the bottom of the page.

Design system: light background throughout (for readability in interviews);
UI chrome (buttons, tags, sidebar accents) is neutral black/white/gray;
color is reserved for the charts only. Token-based, shadcn/ui-inspired
semantic pairs — see the DESIGN TOKENS block below for the single source
of truth.

Run locally:
    pip install -r requirements.txt
    streamlit run app.py

Set your Gemini API key locally in .streamlit/secrets.toml (NOT committed to
git — see .gitignore). The file should contain ONLY this one line:
    GEMINI_API_KEY = "your-key-here"

On Streamlit Community Cloud, set the same key under
App settings -> Secrets in the web dashboard.
"""

import time
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Job Search BI Dashboard", layout="wide", page_icon="📊")

DATA_PATH = "job_applications_clean.csv"

# If Gemini gives a 404 "model not found" error in the future, just change
# this one line to whatever model name the error message suggests.
MODEL_NAME = "gemini-3.6-flash"

# =====================================================================
# DESIGN TOKENS — single source of truth (shadcn/ui-style semantic pairs)
# =====================================================================
TOKENS = {
    "background": "#FFFFFF",
    "foreground": "#1F2937",
    "card": "#FFFFFF",
    "card-foreground": "#1F2937",
    "muted": "#F4F4F5",
    "muted-foreground": "#71717A",
    "primary": "#18181B",
    "primary-foreground": "#FFFFFF",
    "secondary": "#F4F4F5",
    "secondary-foreground": "#18181B",
    "accent": "#E4E4E7",
    "accent-foreground": "#18181B",
    "destructive": "#EF4444",
    "border": "#E4E4E7",
    "input": "#E4E4E7",
    "ring": "#A1A1AA",
    "sidebar": "#FAFAFA",
    "sidebar-foreground": "#1F2937",
    "sidebar-border": "#E4E4E7",
    "sidebar-accent": "#E4E4E7",
    "chart-1": "#F4A785", "chart-2": "#93C5FD", "chart-3": "#86EFAC", "chart-4": "#FCA5A5",
    "chart-5": "#C4B5FD", "chart-6": "#FBBF24", "chart-7": "#67E8F9", "chart-8": "#F9A8D4",
    "radius": "12px", "radius-sm": "8px", "radius-lg": "16px", "radius-xl": "20px",
    "space-1": "4px", "space-2": "8px", "space-3": "12px", "space-4": "16px", "space-6": "24px",
}

PALETTE = [TOKENS[f"chart-{i}"] for i in range(1, 9)]
STATUS_COLOR_MAP = {
    "Pending": TOKENS["chart-2"],
    "Rejected (No Interview)": TOKENS["border"],
    "Rejected after Interview": TOKENS["chart-4"],
    "Offer": TOKENS["chart-3"],
    "Unknown/No Response": TOKENS["chart-5"],
}
px.defaults.color_discrete_sequence = PALETTE

FONT_STACK = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, Helvetica, Arial, sans-serif"

st.markdown(
    f"""
    <style>
    :root {{
        --background: {TOKENS['background']}; --foreground: {TOKENS['foreground']};
        --card: {TOKENS['card']}; --card-foreground: {TOKENS['card-foreground']};
        --muted: {TOKENS['muted']}; --muted-foreground: {TOKENS['muted-foreground']};
        --primary: {TOKENS['primary']}; --primary-foreground: {TOKENS['primary-foreground']};
        --secondary: {TOKENS['secondary']}; --secondary-foreground: {TOKENS['secondary-foreground']};
        --accent: {TOKENS['accent']}; --accent-foreground: {TOKENS['accent-foreground']};
        --destructive: {TOKENS['destructive']}; --border: {TOKENS['border']}; --input: {TOKENS['input']};
        --ring: {TOKENS['ring']}; --sidebar: {TOKENS['sidebar']}; --sidebar-foreground: {TOKENS['sidebar-foreground']};
        --sidebar-border: {TOKENS['sidebar-border']}; --sidebar-accent: {TOKENS['sidebar-accent']};
        --radius: {TOKENS['radius']}; --radius-sm: {TOKENS['radius-sm']}; --radius-lg: {TOKENS['radius-lg']};
    }}
    html, body, [class*="css"] {{ font-family: {FONT_STACK}; }}
    .stApp {{ background-color: var(--background); }}
    [data-testid="stSidebar"] {{ background-color: var(--sidebar); border-right: 1px solid var(--sidebar-border); }}
    div[data-testid="stMetric"] {{
        background-color: var(--card); color: var(--card-foreground); border-radius: var(--radius);
        padding: {TOKENS['space-4']} {TOKENS['space-3']}; border: 1px solid var(--border);
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }}
    div[data-testid="stMetricValue"] {{ color: var(--card-foreground); font-weight: 700; }}
    div[data-testid="stMetricLabel"] {{ color: var(--muted-foreground); }}
    h1, h2, h3 {{ color: var(--foreground); font-weight: 700; }}
    p, .stCaption, [data-testid="stCaptionContainer"] {{ color: var(--muted-foreground); }}
    hr {{ border-color: var(--border) !important; }}
    .stDataFrame {{ border: 1px solid var(--border); border-radius: var(--radius-sm); }}
    span[data-baseweb="tag"] {{
        background-color: var(--accent) !important; color: var(--accent-foreground) !important;
        border-radius: 999px !important; border: none !important;
    }}
    div.stButton > button[kind="primary"] {{
        background-color: var(--primary); color: var(--primary-foreground); border-radius: 999px;
        border: none; padding: {TOKENS['space-2']} {TOKENS['space-6']}; font-weight: 600;
    }}
    div.stButton > button[kind="primary"]:hover {{ background-color: #000000; }}
    div.stButton > button[kind="secondary"] {{
        background-color: var(--secondary); color: var(--secondary-foreground);
        border-radius: 999px; border: 1px solid var(--border);
    }}
    button:focus-visible, input:focus-visible, textarea:focus-visible {{
        outline: 2px solid var(--ring) !important; outline-offset: 1px;
    }}
    [data-testid="stChatInput"] {{ border-radius: 999px; border: 1px solid var(--input); }}
    div[data-testid="stSegmentedControl"] label {{ border-radius: 999px !important; }}
    .chat-window [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: var(--card); border-radius: var(--radius-lg); border-color: var(--border) !important;
    }}
    @media (max-width: 640px) {{
        div[data-testid="stMetric"] {{ padding: {TOKENS['space-3']} {TOKENS['space-2']}; }}
        .block-container {{ padding-left: {TOKENS['space-3']}; padding-right: {TOKENS['space-3']}; }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["apply_date"])
    df["apply_month"] = df["apply_date"].dt.to_period("M").astype(str)
    return df


def pct(n, d):
    return round(100 * n / d, 1) if d else 0.0


CHART_LAYOUT = dict(paper_bgcolor=TOKENS["background"], plot_bgcolor=TOKENS["background"],
                     font=dict(color=TOKENS["foreground"], family=FONT_STACK))


def style_fig(fig):
    fig.update_layout(**CHART_LAYOUT)
    return fig


def send_with_retry(obj, method_name, *args, retries=1, delay=2, **kwargs):
    """Retry once after a short delay on a transient 503 (server overloaded)
    error from Gemini — a capacity issue on Google's side, not local."""
    fn = getattr(obj, method_name)
    last_err = None
    for attempt in range(retries + 1):
        try:
            return fn(*args, **kwargs)
        except Exception as e:
            last_err = e
            if "503" in str(e) and attempt < retries:
                time.sleep(delay)
                continue
            raise last_err


df_all = load_data(DATA_PATH)

# ----------------------------- Sidebar filters -----------------------------
st.sidebar.title("🔎 Filters")
st.sidebar.caption("Scope: Germany job applications")

min_d, max_d = df_all["apply_date"].min(), df_all["apply_date"].max()
date_range = st.sidebar.date_input(
    "Application date range", value=(min_d, max_d), min_value=min_d, max_value=max_d
)

roles = sorted(df_all["role_category"].dropna().unique())
sel_roles = st.sidebar.multiselect("Role category", roles, default=roles)

sources = sorted(df_all["source"].dropna().unique())
sel_sources = st.sidebar.multiselect("Source / channel", sources, default=sources)

mask = (
    (df_all["apply_date"] >= pd.to_datetime(date_range[0]))
    & (df_all["apply_date"] <= pd.to_datetime(date_range[1]))
    & (df_all["role_category"].isin(sel_roles))
    & (df_all["source"].isin(sel_sources))
)
df = df_all.loc[mask].copy()


@st.dialog("📄 Filtered data", width="large")
def show_filtered_data():
    st.caption(f"{len(df):,} rows match your current sidebar filters.")
    st.dataframe(df.sort_values("apply_date", ascending=False), width="stretch")


st.sidebar.divider()
if st.sidebar.button("📄 View filtered data", type="secondary"):
    show_filtered_data()

st.title("📊 Job Search BI Dashboard")
st.caption("Personal job-application tracking data — Python + Streamlit + Plotly, with a Gemini AI layer on top.")

if df.empty:
    st.warning("No data matches the current filters. Adjust filters in the sidebar.")
    st.stop()

# ----------------------------- KPI row -----------------------------
total_apps = len(df)
interviews = int(df["reached_interview"].sum())
offers = int(df["got_offer"].sum())
pending = int((df["status_clean"] == "Pending").sum())
weeks_span = max((df["apply_date"].max() - df["apply_date"].min()).days / 7, 1)
apps_per_week = round(total_apps / weeks_span, 1)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Applications", f"{total_apps:,}")
k2.metric("Interview Rate", f"{pct(interviews, total_apps)}%", f"{interviews} interviews")
k3.metric("Offers", offers)
k4.metric("Still Pending", pending)
k5.metric("Avg Applications / Week", apps_per_week)

st.divider()

# ----------------------------- Trend + Funnel -----------------------------
c1, c2 = st.columns((2, 1))

with c1:
    st.subheader("Applications Over Time by Outcome")
    trend = df.groupby(["apply_month", "status_clean"]).size().reset_index(name="count")
    fig = px.bar(trend, x="apply_month", y="count", color="status_clean", barmode="stack",
                 color_discrete_map=STATUS_COLOR_MAP,
                 labels={"apply_month": "Month", "count": "Applications", "status_clean": "Status"})
    fig.update_layout(legend_title_text="Status", xaxis_title=None)
    st.plotly_chart(style_fig(fig), use_container_width=True)

with c2:
    st.subheader("Application Funnel")
    funnel_df = pd.DataFrame({"Stage": ["Applied", "Reached Interview", "Offer"],
                               "Count": [total_apps, interviews, offers]})
    fig_funnel = px.funnel(funnel_df, x="Count", y="Stage", color_discrete_sequence=[TOKENS["chart-2"]])
    st.plotly_chart(style_fig(fig_funnel), use_container_width=True)

st.divider()

# ----------------------------- Channel / Role effectiveness -----------------------------
c3, c4 = st.columns(2)


def effectiveness_table(group_col, min_n=5):
    g = df.groupby(group_col).agg(
        applications=("job_title", "count"), interviews=("reached_interview", "sum"), offers=("got_offer", "sum"),
    )
    g["interview_rate_%"] = (100 * g["interviews"] / g["applications"]).round(1)
    g = g[g["applications"] >= min_n].sort_values("interview_rate_%", ascending=False)
    return g.reset_index()


src_tbl = effectiveness_table("source", min_n=3)
role_tbl = effectiveness_table("role_category", min_n=5)

with c3:
    st.subheader("Effectiveness by Channel")
    fig_src = px.bar(src_tbl, x="source", y="interview_rate_%", text="applications",
                      labels={"source": "Channel", "interview_rate_%": "Interview Rate (%)"},
                      color_discrete_sequence=[TOKENS["chart-1"]])
    st.plotly_chart(style_fig(fig_src), use_container_width=True)
    st.dataframe(src_tbl, width="stretch", hide_index=True)

with c4:
    st.subheader("Effectiveness by Role Category")
    fig_role = px.bar(role_tbl, x="role_category", y="interview_rate_%", text="applications",
                       labels={"role_category": "Role Category", "interview_rate_%": "Interview Rate (%)"},
                       color_discrete_sequence=[TOKENS["chart-3"]])
    st.plotly_chart(style_fig(fig_role), use_container_width=True)
    st.dataframe(role_tbl, width="stretch", hide_index=True)

st.divider()

# ----------------------------- Location / Work type -----------------------------
c5, c6 = st.columns(2)

with c5:
    st.subheader("Applications by Work Type")
    wt = df["working_type"].value_counts().reset_index()
    wt.columns = ["working_type", "count"]
    fig_wt = px.pie(wt, names="working_type", values="count", hole=0.5, color_discrete_sequence=PALETTE)
    fig_wt.update_traces(marker=dict(line=dict(color=TOKENS["background"], width=2)))
    st.plotly_chart(style_fig(fig_wt), use_container_width=True)

with c6:
    st.subheader("Top 10 Cities Applied To")
    top_cities = df["city"].value_counts().head(10).reset_index()
    top_cities.columns = ["city", "count"]
    fig_city = px.bar(top_cities, x="count", y="city", orientation="h", color_discrete_sequence=[TOKENS["chart-5"]])
    fig_city.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(style_fig(fig_city), use_container_width=True)

st.divider()

# ----------------------------- Rule-based Insights (Layer 1 BI) -----------------------------
st.subheader("🧭 Rule-Based Strategy Insights (BI layer)")
st.caption("Deterministic, fully explainable — computed directly from the data with no AI involved.")

insights = []
if not src_tbl.empty:
    best_src = src_tbl.iloc[0]
    insights.append(f"**Best channel:** '{best_src['source']}' has the highest interview rate "
                     f"({best_src['interview_rate_%']}%, n={int(best_src['applications'])}).")
if not role_tbl.empty:
    best_role = role_tbl.iloc[0]
    insights.append(f"**Best-fit role type:** '{best_role['role_category']}' converts best "
                     f"({best_role['interview_rate_%']}%, n={int(best_role['applications'])}).")
if df["used_optimized_materials"].sum() >= 5:
    opt_rate = pct(df.loc[df["used_optimized_materials"], "reached_interview"].sum(), df["used_optimized_materials"].sum())
    base_rate = pct(df.loc[~df["used_optimized_materials"], "reached_interview"].sum(), (~df["used_optimized_materials"]).sum())
    if opt_rate > base_rate:
        insights.append(f"**Tailored materials work:** {opt_rate}% vs {base_rate}% interview rate without tailoring.")
if pending / total_apps > 0.3:
    insights.append(f"**Follow-up backlog:** {pending} applications ({pct(pending, total_apps)}%) are still Pending.")
if not insights:
    insights.append("Not enough data in the current filter to generate insights.")
for i in insights:
    st.markdown(f"- {i}")

st.divider()

# ----------------------------- AI Layer (Gemini via google-genai) -----------------------------
# This is the LAST section on the page on purpose — st.chat_input is always
# pinned to the bottom of the viewport, so keeping nothing after this
# section makes the input box feel directly attached to the chat window.
st.subheader("🤖 AI Layer — Gemini-Powered Analysis")
st.caption(
    "This section sends only aggregated statistics (never raw rows) to Google Gemini "
    "to generate natural-language strategy advice and answer ad-hoc questions."
)

genai_sdk = None
GEMINI_KEY = None
try:
    from google import genai as genai_sdk
except Exception as e:
    st.error(f"Failed to import google-genai: {e}")

try:
    GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", None)
except Exception as e:
    st.error(f"Failed to read secrets: {e}")

if not GEMINI_KEY or genai_sdk is None:
    st.info(
        "No Gemini API key found. Add `GEMINI_API_KEY = \"your-key\"` to "
        "`.streamlit/secrets.toml` (local, containing ONLY that one line) or "
        "to your app's Secrets on Streamlit Community Cloud to activate this section."
    )
else:
    if "gemini_client" not in st.session_state:
        st.session_state["gemini_client"] = genai_sdk.Client(api_key=GEMINI_KEY)
    client = st.session_state["gemini_client"]

    def build_context() -> str:
        lines = [
            f"Total applications: {total_apps}",
            f"Interview rate: {pct(interviews, total_apps)}% ({interviews} interviews)",
            f"Offers: {offers}",
            f"Still pending: {pending} ({pct(pending, total_apps)}%)",
            f"Average applications per week: {apps_per_week}",
            "", "Interview rate by channel (min 3 applications):",
        ]
        for _, r in src_tbl.iterrows():
            lines.append(f"- {r['source']}: {r['interview_rate_%']}% (n={int(r['applications'])}, offers={int(r['offers'])})")
        lines.append("")
        lines.append("Interview rate by role category (min 5 applications):")
        for _, r in role_tbl.iterrows():
            lines.append(f"- {r['role_category']}: {r['interview_rate_%']}% (n={int(r['applications'])}, offers={int(r['offers'])})")
        return "\n".join(lines)

    context_str = build_context()

    section = st.segmented_control(
        "AI section",
        ["📝 AI Strategy Summary", "💬 Ask AI about your data"],
        default="📝 AI Strategy Summary",
        key="ai_section",
        label_visibility="collapsed",
    )
    if section is None:
        section = st.session_state.get("ai_section") or "📝 AI Strategy Summary"

    if section == "📝 AI Strategy Summary":
        if st.button("Generate AI Strategy Summary", type="primary"):
            with st.spinner("Asking Gemini..."):
                prompt = (
                    "You are a career strategy analyst. Based ONLY on the aggregated "
                    "job-application statistics below, write a concise (150-200 words) "
                    "strategy memo for the job seeker: what's working, what to stop doing, "
                    "and 2-3 concrete next actions. Be direct and specific, referencing the "
                    "actual numbers.\n\n" + context_str
                )
                try:
                    response = send_with_retry(client.models, "generate_content", model=MODEL_NAME, contents=prompt)
                    st.session_state["ai_summary"] = response.text
                except Exception as e:
                    st.error(f"Gemini request failed: {e}")

        if "ai_summary" in st.session_state:
            st.markdown(st.session_state["ai_summary"])

    else:
        if "gemini_chat" not in st.session_state:
            st.session_state["gemini_chat"] = client.chats.create(
                model=MODEL_NAME,
                config={
                    "system_instruction": (
                        "You are a helpful career data analyst assistant for a job "
                        "seeker. Answer questions using ONLY the aggregated statistics "
                        "below (never invent numbers). If the data can't answer a "
                        "question, say so honestly. Keep answers concise.\n\n" + context_str
                    )
                },
            )
        if "chat_history" not in st.session_state:
            st.session_state["chat_history"] = []

        col_a, col_b = st.columns([5, 1])
        with col_b:
            if st.button("🔄 Reset chat", type="secondary"):
                st.session_state.pop("gemini_chat", None)
                st.session_state["chat_history"] = []
                st.rerun()

        st.markdown('<div class="chat-window">', unsafe_allow_html=True)
        chat_box = st.container(height=430, border=True)
        with chat_box:
            if not st.session_state["chat_history"]:
                st.caption("Ask a question below to start the conversation — e.g. "
                           "\"Which channel should I focus on next month?\"")
            for role, msg in st.session_state["chat_history"]:
                with st.chat_message(role):
                    st.markdown(msg)
        st.markdown('</div>', unsafe_allow_html=True)

        user_q = st.chat_input("Type your message...")
        if user_q:
            st.session_state["chat_history"].append(("user", user_q))
            with st.spinner("Thinking..."):
                try:
                    response = send_with_retry(st.session_state["gemini_chat"], "send_message", user_q)
                    answer = response.text
                except Exception as e:
                    answer = f"Gemini request failed: {e}"
            st.session_state["chat_history"].append(("assistant", answer))
            st.rerun()
