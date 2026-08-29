"""
Job Search BI + AI Dashboard
------------------------------
Layer 1 (BI): deterministic KPIs, charts, and rule-based effectiveness tables
built from a cleaned personal job-application dataset.

Layer 2 (AI): a Gemini-powered natural-language layer on top of Layer 1's
already-computed statistics — an "AI Strategy Summary" and an "Ask AI about
your data" chat. The AI never sees raw row-level data, only aggregated
numbers, which keeps it fast, cheap, and privacy-safe for a public demo.

Uses the current `google-genai` SDK (the older `google-generativeai` package
is deprecated by Google).

Run locally:
    pip install -r requirements.txt
    streamlit run app.py

Set your Gemini API key locally in .streamlit/secrets.toml (NOT committed to
git — see .gitignore). The file should contain ONLY this one line:
    GEMINI_API_KEY = "your-key-here"

On Streamlit Community Cloud, set the same key under
App settings -> Secrets in the web dashboard.
"""

import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Job Search BI Dashboard", layout="wide", page_icon="📊")

DATA_PATH = "job_applications_clean.csv"

# If Gemini gives a 404 "model not found" error in the future, just change
# this one line to whatever model name the error message suggests.
MODEL_NAME = "gemini-3.6-flash"

# ----------------------------- Light rice-white theme -----------------------------
BG = "#FDFBF6"
CARD_BG = "#F7F3EA"
BORDER = "#EAE4D6"
TEXT_MUTED = "#4A463F"
ACCENT = "#A9A69C"

st.markdown(
    f"""
    <style>
    .stApp {{ background-color: {BG}; }}
    [data-testid="stSidebar"] {{ background-color: {CARD_BG}; }}
    div[data-testid="stMetric"] {{
        background-color: {CARD_BG}; border-radius: 12px; padding: 14px 10px;
        border: 1px solid {BORDER};
    }}
    div[data-testid="stMetricValue"] {{ color: {TEXT_MUTED}; }}
    h1, h2, h3 {{ color: {TEXT_MUTED}; font-weight: 600; }}
    hr {{ border-color: {BORDER} !important; }}
    .stDataFrame {{ border: 1px solid {BORDER}; border-radius: 8px; }}
    span[data-baseweb="tag"] {{ background-color: {ACCENT} !important; color: white !important; }}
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
                 labels={"apply_month": "Month", "count": "Applications", "status_clean": "Status"})
    fig.update_layout(legend_title_text="Status", xaxis_title=None)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.subheader("Application Funnel")
    funnel_df = pd.DataFrame({"Stage": ["Applied", "Reached Interview", "Offer"],
                               "Count": [total_apps, interviews, offers]})
    fig_funnel = px.funnel(funnel_df, x="Count", y="Stage")
    st.plotly_chart(fig_funnel, use_container_width=True)

st.divider()

# ----------------------------- Channel / Role effectiveness -----------------------------
c3, c4 = st.columns(2)


def effectiveness_table(group_col, min_n=5):
    g = df.groupby(group_col).agg(
        applications=("job_title", "count"),
        interviews=("reached_interview", "sum"),
        offers=("got_offer", "sum"),
    )
    g["interview_rate_%"] = (100 * g["interviews"] / g["applications"]).round(1)
    g = g[g["applications"] >= min_n].sort_values("interview_rate_%", ascending=False)
    return g.reset_index()


src_tbl = effectiveness_table("source", min_n=3)
role_tbl = effectiveness_table("role_category", min_n=5)

with c3:
    st.subheader("Effectiveness by Channel")
    fig_src = px.bar(src_tbl, x="source", y="interview_rate_%", text="applications",
                      labels={"source": "Channel", "interview_rate_%": "Interview Rate (%)"})
    st.plotly_chart(fig_src, use_container_width=True)
    st.dataframe(src_tbl, width="stretch", hide_index=True)

with c4:
    st.subheader("Effectiveness by Role Category")
    fig_role = px.bar(role_tbl, x="role_category", y="interview_rate_%", text="applications",
                       labels={"role_category": "Role Category", "interview_rate_%": "Interview Rate (%)"})
    st.plotly_chart(fig_role, use_container_width=True)
    st.dataframe(role_tbl, width="stretch", hide_index=True)

st.divider()

# ----------------------------- Location / Work type -----------------------------
c5, c6 = st.columns(2)

with c5:
    st.subheader("Applications by Work Type")
    wt = df["working_type"].value_counts().reset_index()
    wt.columns = ["working_type", "count"]
    fig_wt = px.pie(wt, names="working_type", values="count", hole=0.4)
    st.plotly_chart(fig_wt, use_container_width=True)

with c6:
    st.subheader("Top 10 Cities Applied To")
    top_cities = df["city"].value_counts().head(10).reset_index()
    top_cities.columns = ["city", "count"]
    fig_city = px.bar(top_cities, x="count", y="city", orientation="h")
    fig_city.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_city, use_container_width=True)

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
    client = genai_sdk.Client(api_key=GEMINI_KEY)

    def build_context() -> str:
        lines = [
            f"Total applications: {total_apps}",
            f"Interview rate: {pct(interviews, total_apps)}% ({interviews} interviews)",
            f"Offers: {offers}",
            f"Still pending: {pending} ({pct(pending, total_apps)}%)",
            f"Average applications per week: {apps_per_week}",
            "",
            "Interview rate by channel (min 3 applications):",
        ]
        for _, r in src_tbl.iterrows():
            lines.append(f"- {r['source']}: {r['interview_rate_%']}% (n={int(r['applications'])}, offers={int(r['offers'])})")
        lines.append("")
        lines.append("Interview rate by role category (min 5 applications):")
        for _, r in role_tbl.iterrows():
            lines.append(f"- {r['role_category']}: {r['interview_rate_%']}% (n={int(r['applications'])}, offers={int(r['offers'])})")
        return "\n".join(lines)

    context_str = build_context()

    tab1, tab2 = st.tabs(["📝 AI Strategy Summary", "💬 Ask AI about your data"])

    with tab1:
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
                    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
                    st.session_state["ai_summary"] = response.text
                except Exception as e:
                    st.error(f"Gemini request failed: {e}")

        if "ai_summary" in st.session_state:
            st.markdown(st.session_state["ai_summary"])

    with tab2:
        if "chat_history" not in st.session_state:
            st.session_state["chat_history"] = []

        for role, msg in st.session_state["chat_history"]:
            with st.chat_message(role):
                st.markdown(msg)

        user_q = st.chat_input("e.g. Which channel should I focus on next month?")
        if user_q:
            st.session_state["chat_history"].append(("user", user_q))
            with st.chat_message("user"):
                st.markdown(user_q)
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    prompt = (
                        "You are a helpful career data analyst assistant. Answer the "
                        "user's question using ONLY the aggregated statistics below. "
                        "If the data can't answer the question, say so honestly.\n\n"
                        f"{context_str}\n\nQuestion: {user_q}"
                    )
                    try:
                        response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
                        answer = response.text
                    except Exception as e:
                        answer = f"Gemini request failed: {e}"
                    st.markdown(answer)
            st.session_state["chat_history"].append(("assistant", answer))

st.divider()
with st.expander("📄 View filtered data"):
    st.dataframe(df.sort_values("apply_date", ascending=False), width="stretch")
