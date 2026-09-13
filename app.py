import time
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="Job Search Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = Path("job_applications_clean.csv")
WORKSPACE_PATH = Path("job_applications_workspace.csv")
MODEL_NAME = "gemini-3.6-flash"

TOKENS = {
    "background": "#F8F8F6",
    "surface": "#FFFFFF",
    "foreground": "#18181B",
    "muted": "#F1F1EF",
    "muted_foreground": "#707070",
    "border": "#E5E5E2",
    "primary": "#1F4D45",
    "primary_foreground": "#FFFFFF",
    "pending": "#8BBBEF",
    "interview": "#6E78D8",
    "offer": "#7DDEA1",
    "rejected": "#F0A0A0",
    "no_response": "#D7D7D7",
    "purple": "#B7A5E8",
    "orange": "#F3A275",
}

FONT_STACK = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, Helvetica, Arial, sans-serif"

STATUS_OPTIONS = [
    "Pending",
    "Reached Interview",
    "Interview",
    "Offer",
    "Rejected (No Interview)",
    "Rejected after Interview",
    "Unknown/No Response",
]

STATUS_COLOR_MAP = {
    "Pending": TOKENS["pending"],
    "Reached Interview": TOKENS["interview"],
    "Interview": TOKENS["interview"],
    "Offer": TOKENS["offer"],
    "Rejected (No Interview)": TOKENS["no_response"],
    "Rejected after Interview": TOKENS["rejected"],
    "Unknown/No Response": "#C4B5FD",
}

WORKSPACE_DEFAULTS = {
    "priority": "Medium",
    "next_action": "",
    "follow_up_date": pd.NaT,
    "notes": "",
    "cv_version": "",
    "job_url": "",
    "last_updated": pd.NaT,
}

CHART_LAYOUT = {
    "paper_bgcolor": TOKENS["surface"],
    "plot_bgcolor": TOKENS["surface"],
    "font": {
        "color": TOKENS["foreground"],
        "family": FONT_STACK,
    },
    "margin": {
        "l": 12,
        "r": 12,
        "t": 36,
        "b": 12,
    },
}


st.markdown(
    f"""
    <style>
        html, body, [class*="css"] {{
            font-family: {FONT_STACK};
        }}

        .stApp {{
            background: {TOKENS["background"]};
            color: {TOKENS["foreground"]};
        }}

        .block-container {{
            max-width: 1450px;
            padding-top: 2.2rem;
            padding-bottom: 4rem;
        }}

        [data-testid="stSidebar"] {{
            background: #FBFBFA;
            border-right: 1px solid {TOKENS["border"]};
        }}

        [data-testid="stSidebar"] h1 {{
            font-size: 1.25rem;
        }}

        h1, h2, h3 {{
            color: {TOKENS["foreground"]};
            letter-spacing: -0.025em;
        }}

        div[data-testid="stMetric"] {{
            background: {TOKENS["surface"]};
            border: 1px solid {TOKENS["border"]};
            border-radius: 14px;
            padding: 18px 16px;
            min-height: 126px;
            box-shadow: 0 1px 2px rgba(0, 0, 0, 0.025);
        }}

        div[data-testid="stMetricLabel"] {{
            color: {TOKENS["muted_foreground"]};
            font-size: 0.82rem;
            font-weight: 550;
        }}

        div[data-testid="stMetricValue"] {{
            color: {TOKENS["foreground"]};
            font-size: 1.85rem;
            font-weight: 720;
            letter-spacing: -0.04em;
        }}

        .hero-eyebrow {{
            color: {TOKENS["primary"]};
            font-size: 0.76rem;
            font-weight: 750;
            letter-spacing: 0.10em;
            text-transform: uppercase;
            margin-bottom: 0.35rem;
        }}

        .hero-title {{
            color: {TOKENS["foreground"]};
            font-size: 2.25rem;
            font-weight: 760;
            letter-spacing: -0.055em;
            line-height: 1.12;
            margin-bottom: 0.5rem;
        }}

        .hero-subtitle {{
            color: {TOKENS["muted_foreground"]};
            font-size: 1rem;
            line-height: 1.55;
            max-width: 720px;
        }}

        .meta-line {{
            color: {TOKENS["muted_foreground"]};
            font-size: 0.80rem;
            text-align: right;
            padding-top: 1.1rem;
            line-height: 1.55;
        }}

        .section-label {{
            color: {TOKENS["foreground"]};
            font-size: 1.12rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            margin-bottom: 0.15rem;
        }}

        .section-caption {{
            color: {TOKENS["muted_foreground"]};
            font-size: 0.84rem;
            margin-bottom: 0.9rem;
        }}

        .surface-card {{
            background: {TOKENS["surface"]};
            border: 1px solid {TOKENS["border"]};
            border-radius: 14px;
            padding: 18px;
            min-height: 100%;
        }}

        .action-item {{
            display: flex;
            gap: 12px;
            align-items: flex-start;
            padding: 13px 0;
            border-bottom: 1px solid {TOKENS["border"]};
        }}

        .action-item:last-child {{
            border-bottom: 0;
            padding-bottom: 0;
        }}

        .action-dot {{
            width: 9px;
            height: 9px;
            min-width: 9px;
            border-radius: 50%;
            background: {TOKENS["primary"]};
            margin-top: 5px;
        }}

        .action-title {{
            color: {TOKENS["foreground"]};
            font-size: 0.91rem;
            font-weight: 650;
            margin-bottom: 2px;
        }}

        .action-detail {{
            color: {TOKENS["muted_foreground"]};
            font-size: 0.80rem;
            line-height: 1.4;
        }}

        .pipeline-row {{
            display: grid;
            grid-template-columns: 142px 1fr 70px;
            align-items: center;
            gap: 12px;
            padding: 10px 0;
        }}

        .pipeline-name {{
            color: {TOKENS["foreground"]};
            font-size: 0.87rem;
            font-weight: 600;
        }}

        .pipeline-track {{
            width: 100%;
            height: 9px;
            background: {TOKENS["muted"]};
            border-radius: 999px;
            overflow: hidden;
        }}

        .pipeline-fill {{
            height: 100%;
            border-radius: 999px;
        }}

        .pipeline-value {{
            color: {TOKENS["muted_foreground"]};
            font-size: 0.79rem;
            text-align: right;
            white-space: nowrap;
        }}

        .insight-box {{
            background: #F2F7F5;
            border: 1px solid #DCEBE5;
            border-radius: 12px;
            padding: 14px 16px;
            color: {TOKENS["foreground"]};
            font-size: 0.88rem;
            line-height: 1.5;
            margin-top: 12px;
        }}

        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            border-bottom: 1px solid {TOKENS["border"]};
        }}

        .stTabs [data-baseweb="tab"] {{
            color: {TOKENS["muted_foreground"]};
            border-radius: 8px 8px 0 0;
            font-weight: 600;
            padding: 10px 14px;
        }}

        .stTabs [aria-selected="true"] {{
            color: {TOKENS["foreground"]};
            background: {TOKENS["surface"]};
        }}

        .stButton > button {{
            border-radius: 999px;
            font-weight: 650;
            border: 1px solid {TOKENS["border"]};
        }}

        .stButton > button[kind="primary"] {{
            background: {TOKENS["primary"]};
            color: {TOKENS["primary_foreground"]};
            border-color: {TOKENS["primary"]};
        }}

        .stButton > button[kind="primary"]:hover {{
            background: #173B35;
            border-color: #173B35;
        }}

        .stDataFrame {{
            border: 1px solid {TOKENS["border"]};
            border-radius: 12px;
            overflow: hidden;
        }}

        span[data-baseweb="tag"] {{
            background: #ECECEA !important;
            color: {TOKENS["foreground"]} !important;
            border-radius: 999px !important;
        }}

        [data-testid="stChatInput"] {{
            border: 1px solid {TOKENS["border"]};
            border-radius: 14px;
        }}

        @media (max-width: 800px) {{
            .hero-title {{
                font-size: 1.8rem;
            }}

            .meta-line {{
                text-align: left;
                padding-top: 0.8rem;
            }}
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


def pct(numerator, denominator):
    if not denominator:
        return 0.0
    return round(100 * numerator / denominator, 1)


@st.cache_data
def load_data(path_string):
    data = pd.read_csv(path_string, parse_dates=["apply_date"])

    for column, default_value in WORKSPACE_DEFAULTS.items():
        if column not in data.columns:
            data[column] = default_value

    text_workspace_columns = [
        "priority",
        "next_action",
        "notes",
        "cv_version",
        "job_url",
    ]

    for column in text_workspace_columns:
        data[column] = data[column].fillna("").astype(str)

    data["priority"] = data["priority"].replace("", "Medium")

    data["follow_up_date"] = pd.to_datetime(
        data["follow_up_date"],
        errors="coerce",
    )

    data["last_updated"] = pd.to_datetime(
        data["last_updated"],
        errors="coerce",
    )

    data["apply_month"] = data["apply_date"].dt.to_period("M").astype(str)

    return data

def load_workspace_data():
    source_path = WORKSPACE_PATH if WORKSPACE_PATH.exists() else DATA_PATH
    return load_data(str(source_path)).copy()


def save_workspace_data(data):
    output = data.copy()

    for column in ["apply_date", "follow_up_date", "last_updated"]:
        if column in output.columns:
            output[column] = pd.to_datetime(
                output[column],
                errors="coerce",
            ).dt.strftime("%Y-%m-%d")
            output[column] = output[column].fillna("")

    output.to_csv(WORKSPACE_PATH, index=False)
    load_data.clear()


def style_fig(figure, height=None):
    figure.update_layout(**CHART_LAYOUT)

    if height is not None:
        figure.update_layout(height=height)

    figure.update_xaxes(
        showgrid=True,
        gridcolor="#EFEFED",
        zeroline=False,
    )
    figure.update_yaxes(
        showgrid=True,
        gridcolor="#EFEFED",
        zeroline=False,
    )

    return figure


def send_with_retry(object_to_call, method_name, *args, retries=1, delay=2, **kwargs):
    method = getattr(object_to_call, method_name)
    last_error = None

    for attempt in range(retries + 1):
        try:
            return method(*args, **kwargs)
        except Exception as error:
            last_error = error

            if "503" in str(error) and attempt < retries:
                time.sleep(delay)
                continue

            raise last_error


if not DATA_PATH.exists():
    st.error(
        "Cannot find `job_applications_clean.csv`. "
        "Make sure it is in the same folder as `app.py`."
    )
    st.stop()


df_all = load_workspace_data()


# -------------------------------------------------------------------
# Sidebar filters
# -------------------------------------------------------------------
st.sidebar.title("Filters")
st.sidebar.caption("Germany job applications")

min_date = df_all["apply_date"].min()
max_date = df_all["apply_date"].max()

date_range = st.sidebar.date_input(
    "Application date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

roles = sorted(df_all["role_category"].dropna().unique())
sources = sorted(df_all["source"].dropna().unique())

with st.sidebar.expander("Role categories", expanded=False):
    selected_roles = st.multiselect(
        "Choose role categories",
        options=roles,
        default=roles,
        label_visibility="collapsed",
    )

with st.sidebar.expander("Sources / channels", expanded=False):
    selected_sources = st.multiselect(
        "Choose sources",
        options=sources,
        default=sources,
        label_visibility="collapsed",
    )

if len(date_range) != 2:
    st.sidebar.warning("Please select both a start date and an end date.")
    st.stop()

filter_mask = (
    (df_all["apply_date"] >= pd.to_datetime(date_range[0]))
    & (df_all["apply_date"] <= pd.to_datetime(date_range[1]))
    & (df_all["role_category"].isin(selected_roles))
    & (df_all["source"].isin(selected_sources))
)

df = df_all.loc[filter_mask].copy()

st.sidebar.divider()
st.sidebar.caption(f"{len(df):,} applications in the current view.")


@st.dialog("Filtered applications", width="large")
def show_filtered_data():
    candidate_columns = [
        "apply_date",
        "company",
        "job_title",
        "role_category",
        "city",
        "source",
        "status_clean",
        "priority",
        "next_action",
        "follow_up_date",
    ]

    display_columns = [
        column
        for column in candidate_columns
        if column in df.columns
    ]

    st.caption(f"{len(df):,} rows match the active filters.")
    st.dataframe(
        df[display_columns].sort_values("apply_date", ascending=False),
        use_container_width=True,
        hide_index=True,
    )


if st.sidebar.button("View filtered data", use_container_width=True):
    show_filtered_data()


if df.empty:
    st.warning(
        "No applications match the current filters. "
        "Please adjust the filters in the sidebar."
    )
    st.stop()


# -------------------------------------------------------------------
# Derived metrics and BI tables
# -------------------------------------------------------------------
total_apps = len(df)
interviews = int(df["reached_interview"].fillna(False).sum())
offers = int(df["got_offer"].fillna(False).sum())
pending = int((df["status_clean"] == "Pending").sum())
interview_rate = pct(interviews, total_apps)

latest_application = df["apply_date"].max()
days_since_latest = int(
    (pd.Timestamp.today().normalize() - latest_application.normalize()).days
)


def effectiveness_table(group_column, minimum_applications):
    table = df.groupby(group_column).agg(
        applications=("job_title", "count"),
        interviews=("reached_interview", "sum"),
        offers=("got_offer", "sum"),
    )

    table["interview_rate"] = (
        100 * table["interviews"] / table["applications"]
    ).round(1)

    table = table[table["applications"] >= minimum_applications]

    return table.reset_index().sort_values(
        ["interview_rate", "applications"],
        ascending=[False, False],
    )


source_table = effectiveness_table("source", minimum_applications=5)
role_table = effectiveness_table("role_category", minimum_applications=10)

today = pd.Timestamp.today().normalize()

scheduled_follow_up_dates = pd.to_datetime(
    df["follow_up_date"],
    errors="coerce",
)

actionable_statuses = ["Pending", "Reached Interview", "Interview"]

scheduled_follow_up_mask = (
    scheduled_follow_up_dates.notna()
    & (scheduled_follow_up_dates <= today)
    & df["status_clean"].isin(actionable_statuses)
)

follow_up_due = int(scheduled_follow_up_mask.sum())

if follow_up_due == 0:
    pending_df = df.loc[df["status_clean"] == "Pending"].copy()

    if not pending_df.empty:
        pending_df["days_waiting"] = (
            today - pending_df["apply_date"].dt.normalize()
        ).dt.days

        follow_up_due = int((pending_df["days_waiting"] >= 7).sum())

best_source = source_table.iloc[0] if not source_table.empty else None
best_role = role_table.iloc[0] if not role_table.empty else None


# -------------------------------------------------------------------
# Product header
# -------------------------------------------------------------------
header_left, header_right = st.columns([3, 1])

with header_left:
    st.markdown(
        '<div class="hero-eyebrow">Personal analytics workspace</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-title">Job Search Intelligence</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-subtitle">'
        "Track application progress, identify which strategies work, "
        "and decide what to do next."
        "</div>",
        unsafe_allow_html=True,
    )

with header_right:
    st.markdown(
        f'<div class="meta-line">'
        f'Germany · {df["apply_date"].min():%d %b %Y} – '
        f'{df["apply_date"].max():%d %b %Y}<br>'
        f'{total_apps:,} applications in view · '
        f'Last application: {days_since_latest} days ago'
        f"</div>",
        unsafe_allow_html=True,
    )

st.write("")

metric_one, metric_two, metric_three, metric_four = st.columns(4)

metric_one.metric(
    "Total applications",
    f"{total_apps:,}",
    "Current filtered view",
)
metric_two.metric(
    "Interview rate",
    f"{interview_rate}%",
    f"{interviews:,} interviews",
)
metric_three.metric(
    "Active applications",
    f"{pending:,}",
    "Currently pending",
)
metric_four.metric(
    "Offers",
    f"{offers:,}",
    f"{pct(offers, total_apps)}% of applications",
)

st.write("")

tab_overview, tab_insights, tab_data, tab_ai = st.tabs(
    ["Overview", "Insights", "Applications", "AI Coach"]
)


# -------------------------------------------------------------------
# Overview
# -------------------------------------------------------------------
with tab_overview:
    left_column, right_column = st.columns([1.05, 1])

    with left_column:
        st.markdown(
            '<div class="section-label">Next best actions</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="section-caption">'
            "Priorities generated from the current filtered data."
            "</div>",
            unsafe_allow_html=True,
        )

        actions = []

        if follow_up_due > 0:
            actions.append(
                (
                    "Complete pending follow-ups",
                    f"{follow_up_due} application(s) need attention today or are overdue.",
                )
            )

        if best_source is not None:
            actions.append(
                (
                    f"Prioritise {best_source['source']}",
                    f"Observed interview rate: {best_source['interview_rate']}% "
                    f"across {int(best_source['applications'])} applications.",
                )
            )

        if best_role is not None:
            actions.append(
                (
                    f"Focus on {best_role['role_category']}",
                    f"Observed interview rate: {best_role['interview_rate']}% "
                    f"across {int(best_role['applications'])} applications.",
                )
            )

        if not actions:
            actions.append(
                (
                    "Keep building your application dataset",
                    "More applications or updated outcomes are needed to produce reliable action prompts.",
                )
            )

        actions_html = '<div class="surface-card">'

        for title, detail in actions[:3]:
            actions_html += (
                '<div class="action-item">'
                '<div class="action-dot"></div>'
                f'<div><div class="action-title">{title}</div>'
                f'<div class="action-detail">{detail}</div></div>'
                "</div>"
            )

        actions_html += "</div>"

        st.markdown(actions_html, unsafe_allow_html=True)

    with right_column:
        st.markdown(
            '<div class="section-label">Application pipeline</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="section-caption">'
            "Where applications convert — and where the main drop-off occurs."
            "</div>",
            unsafe_allow_html=True,
        )

        pipeline = [
            ("Applied", total_apps, "100.0%", TOKENS["pending"]),
            ("Reached interview", interviews, f"{interview_rate}%", TOKENS["interview"]),
            ("Offer", offers, f"{pct(offers, total_apps)}%", TOKENS["offer"]),
        ]

        pipeline_html = '<div class="surface-card">'

        for stage, count, rate, color in pipeline:
            width = max((count / total_apps) * 100, 1.5) if total_apps else 0

            pipeline_html += (
                '<div class="pipeline-row">'
                f'<div class="pipeline-name">{stage}</div>'
                '<div class="pipeline-track">'
                f'<div class="pipeline-fill" style="width:{width}%; background:{color};"></div>'
                "</div>"
                f'<div class="pipeline-value">{count:,} · {rate}</div>'
                "</div>"
            )

        pipeline_html += (
            '<div class="insight-box">'
            f"<strong>Main conversion gap:</strong> {total_apps - interviews:,} "
            "applications did not reach an interview. Use the Insights tab to focus "
            "your next applications by source and role category."
            "</div>"
        )
        pipeline_html += "</div>"

        st.markdown(pipeline_html, unsafe_allow_html=True)

    st.write("")

    st.markdown(
        '<div class="section-label">Application activity over time</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-caption">'
        "Monthly applications grouped by their current outcome."
        "</div>",
        unsafe_allow_html=True,
    )

    trend = (
        df.groupby(["apply_month", "status_clean"])
        .size()
        .reset_index(name="applications")
    )

    trend_figure = px.bar(
        trend,
        x="apply_month",
        y="applications",
        color="status_clean",
        barmode="stack",
        color_discrete_map=STATUS_COLOR_MAP,
        labels={
            "apply_month": "Month",
            "applications": "Applications",
            "status_clean": "Current status",
        },
    )
    trend_figure.update_layout(
        legend_title_text="Status",
        xaxis_title=None,
        yaxis_title="Applications",
        hovermode="x unified",
    )

    st.plotly_chart(
        style_fig(trend_figure, height=390),
        use_container_width=True,
    )

    overview_left, overview_right = st.columns(2)

    with overview_left:
        st.markdown(
            '<div class="section-label">Where you apply</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="section-caption">'
            "Application volume by work arrangement."
            "</div>",
            unsafe_allow_html=True,
        )

        work_type = df["working_type"].value_counts().reset_index()
        work_type.columns = ["working_type", "applications"]

        work_type_figure = px.pie(
            work_type,
            names="working_type",
            values="applications",
            hole=0.62,
            color_discrete_sequence=[
                TOKENS["primary"],
                TOKENS["pending"],
                TOKENS["purple"],
                TOKENS["orange"],
                TOKENS["no_response"],
            ],
        )
        work_type_figure.update_traces(
            textinfo="percent",
            marker=dict(
                line=dict(
                    color=TOKENS["surface"],
                    width=2,
                )
            ),
        )
        work_type_figure.update_layout(
            showlegend=True,
            legend_title_text=None,
        )

        st.plotly_chart(
            style_fig(work_type_figure, height=340),
            use_container_width=True,
        )

    with overview_right:
        st.markdown(
            '<div class="section-label">Top cities</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="section-caption">'
            "Locations with the highest application volume."
            "</div>",
            unsafe_allow_html=True,
        )

        top_cities = df["city"].value_counts().head(8).reset_index()
        top_cities.columns = ["city", "applications"]

        city_figure = px.bar(
            top_cities.sort_values("applications"),
            x="applications",
            y="city",
            orientation="h",
            text="applications",
            color_discrete_sequence=[TOKENS["purple"]],
            labels={
                "applications": "Applications",
                "city": "",
            },
        )
        city_figure.update_traces(
            textposition="outside",
            cliponaxis=False,
        )
        city_figure.update_layout(
            showlegend=False,
            yaxis=dict(categoryorder="total ascending"),
        )

        st.plotly_chart(
            style_fig(city_figure, height=340),
            use_container_width=True,
        )


# -------------------------------------------------------------------
# Insights
# -------------------------------------------------------------------
with tab_insights:
    st.markdown(
        '<div class="section-label">What is working</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-caption">'
        "Interview conversion by application source and role category. "
        "Groups with too few applications are excluded."
        "</div>",
        unsafe_allow_html=True,
    )

    insight_left, insight_right = st.columns(2)

    with insight_left:
        st.markdown("#### Interview rate by source")

        if source_table.empty:
            st.info("There is not enough source-level data for this analysis.")
        else:
            source_chart = source_table.head(7).sort_values("interview_rate")

            source_figure = px.bar(
                source_chart,
                x="interview_rate",
                y="source",
                orientation="h",
                text="interview_rate",
                color_discrete_sequence=[TOKENS["orange"]],
                labels={
                    "interview_rate": "Interview rate (%)",
                    "source": "",
                },
                hover_data={
                    "applications": True,
                    "interviews": True,
                    "offers": True,
                    "interview_rate": ":.1f",
                },
            )
            source_figure.update_traces(
                texttemplate="%{text:.1f}%",
                textposition="outside",
                cliponaxis=False,
            )
            source_figure.update_layout(showlegend=False)

            st.plotly_chart(
                style_fig(source_figure, height=390),
                use_container_width=True,
            )

            best = source_table.iloc[0]

            st.markdown(
                f'<div class="insight-box"><strong>Signal:</strong> '
                f'<strong>{best["source"]}</strong> has the strongest observed interview rate '
                f'({best["interview_rate"]}%, n={int(best["applications"])}). '
                "Use sample size alongside the percentage when deciding where to invest effort."
                "</div>",
                unsafe_allow_html=True,
            )

    with insight_right:
        st.markdown("#### Interview rate by role category")

        if role_table.empty:
            st.info("There is not enough role-level data for this analysis.")
        else:
            role_chart = role_table.head(7).sort_values("interview_rate")

            role_figure = px.bar(
                role_chart,
                x="interview_rate",
                y="role_category",
                orientation="h",
                text="interview_rate",
                color_discrete_sequence=[TOKENS["offer"]],
                labels={
                    "interview_rate": "Interview rate (%)",
                    "role_category": "",
                },
                hover_data={
                    "applications": True,
                    "interviews": True,
                    "offers": True,
                    "interview_rate": ":.1f",
                },
            )
            role_figure.update_traces(
                texttemplate="%{text:.1f}%",
                textposition="outside",
                cliponaxis=False,
            )
            role_figure.update_layout(showlegend=False)

            st.plotly_chart(
                style_fig(role_figure, height=390),
                use_container_width=True,
            )

            best = role_table.iloc[0]

            st.markdown(
                f'<div class="insight-box"><strong>Signal:</strong> '
                f'<strong>{best["role_category"]}</strong> currently converts best '
                f'({best["interview_rate"]}%, n={int(best["applications"])}). '
                "Treat this as a direction for testing, not a guarantee."
                "</div>",
                unsafe_allow_html=True,
            )

    st.write("")

    st.markdown(
        '<div class="section-label">Evidence-based observations</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-caption">'
        "These observations are calculated directly from the filtered dataset."
        "</div>",
        unsafe_allow_html=True,
    )

    observations = []

    if best_source is not None:
        observations.append(
            f"**Best observed source:** {best_source['source']} has a "
            f"{best_source['interview_rate']}% interview rate across "
            f"{int(best_source['applications'])} applications."
        )

    if best_role is not None:
        observations.append(
            f"**Best observed role category:** {best_role['role_category']} has a "
            f"{best_role['interview_rate']}% interview rate across "
            f"{int(best_role['applications'])} applications."
        )

    if "used_optimized_materials" in df.columns:
        tailored_mask = df["used_optimized_materials"].fillna(False).astype(bool)

        if int(tailored_mask.sum()) >= 5:
            tailored_df = df.loc[tailored_mask]
            standard_df = df.loc[~tailored_mask]

            tailored_rate = pct(
                tailored_df["reached_interview"].fillna(False).sum(),
                len(tailored_df),
            )
            standard_rate = pct(
                standard_df["reached_interview"].fillna(False).sum(),
                len(standard_df),
            )

            observations.append(
                f"**Tailored materials:** interview rate is {tailored_rate}% for "
                f"applications with optimised materials versus {standard_rate}% "
                "for applications without them."
            )

    if follow_up_due > 0:
        observations.append(
            f"**Follow-up backlog:** {follow_up_due} application(s) require attention "
            "today or are overdue."
        )

    if not observations:
        observations.append(
            "Not enough data is available in the current view to generate observations."
        )

    for observation in observations:
        st.markdown(f"- {observation}")


# -------------------------------------------------------------------
# Applications workspace
# -------------------------------------------------------------------
with tab_data:
    st.markdown(
        '<div class="section-label">Applications</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-caption">'
        "Manage your pipeline, priorities, follow-ups, and notes. Changes are saved "
        "to a separate workspace file and never overwrite the original cleaned dataset."
        "</div>",
        unsafe_allow_html=True,
    )

    search_query = st.text_input(
        "Search applications",
        placeholder="Search company, job title, city, role, or source",
        key="application_search",
    )

    workspace_columns = [
        "apply_date",
        "company",
        "job_title",
        "role_category",
        "city",
        "working_type",
        "source",
        "status_clean",
        "priority",
        "next_action",
        "follow_up_date",
        "notes",
        "cv_version",
        "job_url",
        "reached_interview",
        "got_offer",
        "used_optimized_materials",
        "last_updated",
    ]

    available_columns = [
        column
        for column in workspace_columns
        if column in df_all.columns
    ]

    editor_df = df_all[available_columns].copy()

    if search_query:
        searchable_columns = [
            column
            for column in [
                "company",
                "job_title",
                "city",
                "role_category",
                "source",
                "next_action",
                "notes",
            ]
            if column in editor_df.columns
        ]

        search_mask = pd.Series(False, index=editor_df.index)

        for column in searchable_columns:
            search_mask |= editor_df[column].astype(str).str.contains(
                search_query,
                case=False,
                na=False,
            )

        editor_df = editor_df.loc[search_mask].copy()

    toggle_column, _ = st.columns([1, 3])

    with toggle_column:
        show_actionable_only = st.toggle(
            "Show actionable only",
            value=False,
            help="Show pending or interview-stage applications only.",
        )

    if show_actionable_only:
        editor_df = editor_df.loc[
            editor_df["status_clean"].isin(actionable_statuses)
        ].copy()

    st.caption(
        f"{len(editor_df):,} applications shown. Edit workflow fields directly "
        "in the table, then click Save changes."
    )

    column_config = {
        "apply_date": st.column_config.DateColumn(
            "Applied",
            format="YYYY-MM-DD",
            disabled=True,
        ),
        "company": st.column_config.TextColumn(
            "Company",
            disabled=True,
            width="medium",
        ),
        "job_title": st.column_config.TextColumn(
            "Job title",
            disabled=True,
            width="medium",
        ),
        "role_category": st.column_config.TextColumn(
            "Role category",
            disabled=True,
            width="medium",
        ),
        "city": st.column_config.TextColumn(
            "City",
            disabled=True,
        ),
        "working_type": st.column_config.TextColumn(
            "Work type",
            disabled=True,
        ),
        "source": st.column_config.TextColumn(
            "Source",
            disabled=True,
        ),
        "status_clean": st.column_config.SelectboxColumn(
            "Status",
            options=STATUS_OPTIONS,
            required=True,
        ),
        "priority": st.column_config.SelectboxColumn(
            "Priority",
            options=["High", "Medium", "Low"],
            required=True,
        ),
        "next_action": st.column_config.TextColumn(
            "Next action",
            width="large",
        ),
        "follow_up_date": st.column_config.DateColumn(
            "Follow-up date",
            format="YYYY-MM-DD",
        ),
        "notes": st.column_config.TextColumn(
            "Notes",
            width="large",
        ),
        "cv_version": st.column_config.TextColumn(
            "CV version",
        ),
        "job_url": st.column_config.LinkColumn(
            "Job URL",
            display_text="Open job",
        ),
        "reached_interview": st.column_config.CheckboxColumn(
            "Interview",
            disabled=True,
        ),
        "got_offer": st.column_config.CheckboxColumn(
            "Offer",
            disabled=True,
        ),
        "used_optimized_materials": st.column_config.CheckboxColumn(
            "Tailored CV",
            disabled=True,
        ),
        "last_updated": st.column_config.DateColumn(
            "Last updated",
            format="YYYY-MM-DD",
            disabled=True,
        ),
    }

    edited_view = st.data_editor(
        editor_df,
        column_config=column_config,
        hide_index=False,
        use_container_width=True,
        height=560,
        key="application_workspace_editor",
    )

    st.write("")

    save_column, message_column = st.columns([1, 4])

    with save_column:
        save_changes = st.button(
            "Save changes",
            type="primary",
            use_container_width=True,
        )

    with message_column:
        st.caption(
            "Saving creates or updates `job_applications_workspace.csv`. "
            "The original cleaned CSV remains unchanged."
        )

    if save_changes:
        updated_all = df_all.copy()

        for row_index in edited_view.index:
            for column in edited_view.columns:
                if column in updated_all.columns:
                    updated_all.loc[row_index, column] = edited_view.loc[
                        row_index,
                        column,
                    ]

        updated_all["last_updated"] = pd.Timestamp.now().normalize()

        save_workspace_data(updated_all)

        st.success(
            "Changes saved successfully. Reloading the dashboard with your updated workspace data."
        )
        st.rerun()

    st.divider()
    st.markdown("#### Follow-up queue")

    follow_up_view = df_all.copy()
    follow_up_view["follow_up_date"] = pd.to_datetime(
        follow_up_view["follow_up_date"],
        errors="coerce",
    )

    due_follow_ups = follow_up_view.loc[
        (follow_up_view["follow_up_date"].notna())
        & (follow_up_view["follow_up_date"] <= today)
        & (follow_up_view["status_clean"].isin(actionable_statuses))
    ].copy()

    if due_follow_ups.empty:
        st.info("No scheduled follow-ups are due today.")
    else:
        follow_up_columns = [
            column
            for column in [
                "follow_up_date",
                "company",
                "job_title",
                "status_clean",
                "priority",
                "next_action",
                "notes",
            ]
            if column in due_follow_ups.columns
        ]

        st.warning(f"{len(due_follow_ups):,} follow-up task(s) are due or overdue.")

        st.dataframe(
            due_follow_ups[follow_up_columns].sort_values("follow_up_date"),
            use_container_width=True,
            hide_index=True,
        )


# -------------------------------------------------------------------
# AI Coach
# -------------------------------------------------------------------
with tab_ai:
    st.markdown(
        '<div class="section-label">AI Career Coach</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-caption">'
        "Gemini receives aggregated statistics only, not raw application-level records. "
        "Use it to turn the current filtered view into practical next steps."
        "</div>",
        unsafe_allow_html=True,
    )

    genai_sdk = None
    gemini_key = None

    try:
        from google import genai as genai_sdk
    except Exception as error:
        st.error(f"Unable to import google-genai: {error}")

    try:
        gemini_key = st.secrets.get("GEMINI_API_KEY", None)
    except Exception as error:
        st.error(f"Unable to read Streamlit secrets: {error}")

    if not gemini_key or genai_sdk is None:
        st.info(
            "AI Coach is not configured yet. Add "
            '`GEMINI_API_KEY = "your-key"` to `.streamlit/secrets.toml` locally, '
            "or configure it in Streamlit Community Cloud Secrets."
        )
    else:
        if "gemini_client" not in st.session_state:
            st.session_state["gemini_client"] = genai_sdk.Client(
                api_key=gemini_key
            )

        client = st.session_state["gemini_client"]

        def build_ai_context():
            lines = [
                "CURRENT FILTERED JOB-SEARCH DATA",
                f"Total applications: {total_apps}",
                f"Interview rate: {interview_rate}% ({interviews} interviews)",
                f"Offers: {offers}",
                f"Pending applications: {pending}",
                f"Follow-ups due: {follow_up_due}",
                "",
                "Interview rate by source (minimum 5 applications):",
            ]

            for _, row in source_table.iterrows():
                lines.append(
                    f"- {row['source']}: {row['interview_rate']}% "
                    f"(applications={int(row['applications'])}, "
                    f"interviews={int(row['interviews'])}, "
                    f"offers={int(row['offers'])})"
                )

            lines.append("")
            lines.append(
                "Interview rate by role category (minimum 10 applications):"
            )

            for _, row in role_table.iterrows():
                lines.append(
                    f"- {row['role_category']}: {row['interview_rate']}% "
                    f"(applications={int(row['applications'])}, "
                    f"interviews={int(row['interviews'])}, "
                    f"offers={int(row['offers'])})"
                )

            return "\n".join(lines)

        context_string = build_ai_context()

        ai_mode = st.radio(
            "AI mode",
            ["Strategy summary", "Ask about your data"],
            horizontal=True,
            label_visibility="collapsed",
        )

        if ai_mode == "Strategy summary":
            st.markdown(
                '<div class="surface-card">'
                "<strong>What you will receive</strong><br>"
                f'<span style="color:{TOKENS["muted_foreground"]}; font-size:0.88rem;">'
                "A concise strategy memo based only on the aggregate metrics "
                "currently visible in the dashboard."
                "</span></div>",
                unsafe_allow_html=True,
            )

            st.write("")

            if st.button("Generate strategy summary", type="primary"):
                prompt = (
                    "You are a career strategy analyst. Use ONLY the aggregate "
                    "job-search statistics below. Write a 150–200 word memo in English "
                    "with exactly three sections: What the data shows, What to change, "
                    "and Next actions. Reference actual numbers, acknowledge limited "
                    "sample sizes, and do not invent data.\n\n"
                    + context_string
                )

                with st.spinner("Analysing your current view..."):
                    try:
                        response = send_with_retry(
                            client.models,
                            "generate_content",
                            model=MODEL_NAME,
                            contents=prompt,
                        )
                        st.session_state["ai_summary"] = response.text
                    except Exception as error:
                        st.error(f"Gemini request failed: {error}")

            if "ai_summary" in st.session_state:
                st.markdown("#### Strategy memo")
                st.markdown(st.session_state["ai_summary"])

        else:
            chat_context_key = (
                f"{total_apps}-{interviews}-{offers}-{pending}-{follow_up_due}"
            )

            if (
                "gemini_chat" not in st.session_state
                or st.session_state.get("chat_context_key") != chat_context_key
            ):
                st.session_state["gemini_chat"] = client.chats.create(
                    model=MODEL_NAME,
                    config={
                        "system_instruction": (
                            "You are a concise, evidence-based career data analyst. "
                            "Answer using ONLY the aggregate statistics below. "
                            "Never invent personal details or numbers. If the data cannot "
                            "answer the question, say so. Separate observations from "
                            "recommendations.\n\n"
                            + context_string
                        )
                    },
                )
                st.session_state["chat_context_key"] = chat_context_key
                st.session_state["chat_history"] = []

            if "chat_history" not in st.session_state:
                st.session_state["chat_history"] = []

            reset_column, _ = st.columns([1, 5])

            with reset_column:
                if st.button("Reset chat"):
                    st.session_state.pop("gemini_chat", None)
                    st.session_state.pop("chat_context_key", None)
                    st.session_state["chat_history"] = []
                    st.rerun()

            chat_container = st.container(height=420, border=True)

            with chat_container:
                if not st.session_state["chat_history"]:
                    st.caption(
                        'Try: "Which channel should I prioritise next month?" or '
                        '"What does my interview rate suggest I should change?"'
                    )

                for role, message in st.session_state["chat_history"]:
                    with st.chat_message(role):
                        st.markdown(message)

            question = st.chat_input(
                "Ask about the current filtered data..."
            )

            if question:
                st.session_state["chat_history"].append(("user", question))

                with st.spinner("Analysing..."):
                    try:
                        response = send_with_retry(
                            st.session_state["gemini_chat"],
                            "send_message",
                            question,
                        )
                        answer = response.text
                    except Exception as error:
                        answer = f"Gemini request failed: {error}"

                st.session_state["chat_history"].append(("assistant", answer))
                st.rerun()