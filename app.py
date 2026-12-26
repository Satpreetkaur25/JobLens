
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="JobLens | Job Market Intelligence",
    page_icon="📊",
    layout="wide"
)

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
    .stApp {
        background-color: #f5f7fb;
    }

    [data-testid="stSidebar"] {
        background-color: #edf2f8;
        border-right: 1px solid #dce3ed;
    }

    .main-title {
        color: #17365d;
        font-size: 38px;
        font-weight: 750;
        margin-bottom: 0;
    }

    .subtitle {
        color: #52657d;
        font-size: 17px;
        margin-top: 4px;
    }

    .section-title {
        color: #17365d;
        font-size: 22px;
        font-weight: 650;
        margin-top: 18px;
        margin-bottom: 10px;
    }

    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #e0e6ef;
        padding: 18px;
        border-radius: 10px;
        box-shadow: 0 2px 7px rgba(20, 45, 80, 0.04);
    }

    [data-testid="stMetricLabel"] {
        color: #52657d;
    }

    [data-testid="stMetricValue"] {
        color: #17365d;
        font-weight: 700;
    }

    div[data-testid="stDownloadButton"] button {
        background-color: #17365d;
        color: white;
        border-radius: 7px;
        border: none;
    }

    div[data-testid="stDownloadButton"] button:hover {
        background-color: #244d7d;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown('<p class="main-title">📊 JobLens</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="subtitle">Job Market & Salary Intelligence Dashboard</p>',
    unsafe_allow_html=True
)
st.caption(
    "Explore job postings, salary patterns, locations, and in-demand skills."
)

st.divider()

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_sample():
    return pd.read_csv(Path(__file__).parent / "data" / "sample_jobs.csv")


uploaded = st.file_uploader("Upload a CSV file (optional)", type=["csv"])

try:
    raw = pd.read_csv(uploaded) if uploaded is not None else load_sample()
except Exception as exc:
    st.error(f"Could not read the file: {exc}")
    st.stop()

df = raw.copy()
df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]

required = [
    "job_title", "company", "location", "experience_level",
    "salary_min_inr", "salary_max_inr", "skills"
]

missing = [c for c in required if c not in df.columns]

if missing:
    st.warning(
        "Your CSV is missing columns needed for all dashboard charts: "
        + ", ".join(missing)
    )
    st.info("Please use the sample CSV format shown in the README.")
    st.dataframe(df.head(10), use_container_width=True)
    st.stop()

# ---------------- DATA CLEANING ----------------
for col in ["salary_min_inr", "salary_max_inr"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["salary_mid_inr"] = df[
    ["salary_min_inr", "salary_max_inr"]
].mean(axis=1)

df["location"] = df["location"].fillna("Unknown")
df["job_title"] = df["job_title"].fillna("Unknown")
df["experience_level"] = df["experience_level"].fillna("Unknown")
df["skills"] = df["skills"].fillna("")

# ---------------- SIDEBAR FILTERS ----------------
with st.sidebar:
    st.title("🔎 JobLens")
    st.caption("Dashboard Filters")
    st.divider()

    st.subheader("Job Title")
    titles = sorted(df["job_title"].dropna().unique().tolist())
    selected_titles = st.multiselect(
        "Select job roles",
        titles,
        default=titles
    )

    st.subheader("Location")
    locations = sorted(df["location"].dropna().unique().tolist())
    selected_locations = st.multiselect(
        "Select locations",
        locations,
        default=locations
    )

    st.subheader("Experience Level")
    levels = sorted(df["experience_level"].dropna().unique().tolist())
    selected_levels = st.multiselect(
        "Select experience",
        levels,
        default=levels
    )

    st.divider()
    st.caption("JobLens | BCA Data Science Project")

# ---------------- FILTER DATA ----------------
filtered = df[
    df["job_title"].isin(selected_titles)
    & df["location"].isin(selected_locations)
    & df["experience_level"].isin(selected_levels)
].copy()

if filtered.empty:
    st.warning("No rows match those filters. Change the selections in the sidebar.")
    st.stop()

# ---------------- KPI METRICS ----------------
st.markdown(
    '<p class="section-title">📌 Market Overview</p>',
    unsafe_allow_html=True
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Job Postings", f"{len(filtered):,}")
c2.metric("Unique Companies", f"{filtered['company'].nunique():,}")

valid_salary = filtered["salary_mid_inr"].dropna()

c3.metric(
    "Median Salary",
    f"₹{valid_salary.median():,.0f}" if not valid_salary.empty else "N/A"
)

c4.metric("Locations", f"{filtered['location'].nunique():,}")

st.divider()

# ---------------- SALARY AND LOCATION CHARTS ----------------
st.markdown(
    '<p class="section-title">📈 Job Market Analysis</p>',
    unsafe_allow_html=True
)

left, right = st.columns(2)

with left:
    salary_df = filtered.dropna(subset=["salary_mid_inr"])

    if not salary_df.empty:
        salary_by_role = (
            salary_df.groupby("job_title", as_index=False)["salary_mid_inr"]
            .median()
            .sort_values("salary_mid_inr", ascending=False)
        )

        fig = px.bar(
            salary_by_role,
            x="job_title",
            y="salary_mid_inr",
            title="Median Salary by Job Role",
            labels={
                "job_title": "Job Title",
                "salary_mid_inr": "Salary (INR)"
            },
            color_discrete_sequence=["#315b89"]
        )

        fig.update_layout(
            template="plotly_white",
            xaxis_tickangle=-25,
            margin=dict(l=15, r=15, t=55, b=15)
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No usable salary values in the selected data.")

with right:
    loc_counts = (
        filtered["location"]
        .value_counts()
        .rename_axis("location")
        .reset_index(name="postings")
    )

    fig = px.bar(
        loc_counts,
        x="location",
        y="postings",
        title="Job Postings by Location",
        labels={
            "location": "Location",
            "postings": "Number of Postings"
        },
        color_discrete_sequence=["#527da9"]
    )

    fig.update_layout(
        template="plotly_white",
        xaxis_tickangle=-25,
        margin=dict(l=15, r=15, t=55, b=15)
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- SALARY DISTRIBUTION ----------------
st.markdown(
    '<p class="section-title">💰 Salary Distribution</p>',
    unsafe_allow_html=True
)

salary_data = filtered["salary_mid_inr"].dropna()

if not salary_data.empty:
    fig = px.histogram(
        salary_data,
        nbins=10,
        title="Distribution of Salary Midpoints",
        labels={
            "value": "Salary Midpoint (INR)",
            "count": "Number of Jobs"
        },
        color_discrete_sequence=["#315b89"]
    )

    fig.update_layout(
        template="plotly_white",
        margin=dict(l=15, r=15, t=55, b=15)
    )

    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No salary data available.")

# ---------------- EXPERIENCE LEVEL ANALYSIS ----------------
st.markdown(
    '<p class="section-title">👩‍💻 Experience Level Analysis</p>',
    unsafe_allow_html=True
)

experience_counts = (
    filtered["experience_level"]
    .value_counts()
    .rename_axis("experience_level")
    .reset_index(name="job_count")
)

fig = px.pie(
    experience_counts,
    names="experience_level",
    values="job_count",
    title="Job Postings by Experience Level",
    hole=0.35,
    color_discrete_sequence=["#17365d", "#527da9", "#91abc8", "#c6d5e6"]
)

fig.update_layout(
    template="plotly_white",
    margin=dict(l=15, r=15, t=55, b=15)
)

st.plotly_chart(fig, use_container_width=True)


# ---------------- SKILLS ANALYSIS ----------------
st.markdown(
    '<p class="section-title">💡 In-Demand Skills</p>',
    unsafe_allow_html=True
)

skill_rows = []

for _, row in filtered.iterrows():
    for skill in str(row["skills"]).split(","):
        skill = skill.strip()
        if skill:
            skill_rows.append({"skill": skill})

if skill_rows:
    skill_counts = (
        pd.DataFrame(skill_rows)["skill"]
        .value_counts()
        .head(12)
        .rename_axis("skill")
        .reset_index(name="mentions")
    )

    fig = px.bar(
        skill_counts.sort_values("mentions"),
        x="mentions",
        y="skill",
        orientation="h",
        title="Most Frequently Listed Skills",
        labels={
            "mentions": "Number of Mentions",
            "skill": "Skill"
        },
        color_discrete_sequence=["#315b89"]
    )

    fig.update_layout(
        template="plotly_white",
        margin=dict(l=15, r=15, t=55, b=15)
    )

    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No skill information available.")

st.divider()

# ---------------- AUTOMATIC INSIGHTS ----------------
st.markdown(
    '<p class="section-title">🧠 Key Insights & Findings</p>',
    unsafe_allow_html=True
)

insight1, insight2 = st.columns(2)

with insight1:
    top_location = filtered["location"].value_counts().idxmax()
    st.info(
        f"📍 **Top Hiring Location:** {top_location} "
        f"({filtered['location'].value_counts().max()} job postings)"
    )

    if not valid_salary.empty:
        salary_by_role = (
            filtered.dropna(subset=["salary_mid_inr"])
            .groupby("job_title")["salary_mid_inr"]
            .median()
        )
        if not salary_by_role.empty:
            top_salary_role = salary_by_role.idxmax()
            st.success(
                f"💰 **Highest Median Salary Role:** {top_salary_role} "
                f"(₹{salary_by_role.max():,.0f})"
            )

with insight2:
    if skill_rows:
        top_skill = pd.DataFrame(skill_rows)["skill"].value_counts()
        st.info(
            f"💡 **Most Mentioned Skill:** {top_skill.index[0]} "
            f"({top_skill.iloc[0]} mentions)"
        )

    top_experience = filtered["experience_level"].value_counts()
    if not top_experience.empty:
        st.success(
            f"👩‍💻 **Most Common Experience Level:** "
            f"{top_experience.index[0]} ({top_experience.iloc[0]} jobs)"
        )


# ---------------- JOB POSTINGS TABLE ----------------
st.markdown(
    '<p class="section-title">📋 Filtered Job Postings</p>',
    unsafe_allow_html=True
)

display_cols = [
    "job_title", "company", "location", "experience_level",
    "salary_min_inr", "salary_max_inr", "skills"
]

st.dataframe(
    filtered[display_cols],
    use_container_width=True,
    hide_index=True
)

csv_bytes = filtered[display_cols].to_csv(index=False).encode("utf-8")

st.download_button(
    "⬇️ Download Filtered Data as CSV",
    data=csv_bytes,
    file_name="joblens_filtered_jobs.csv",
    mime="text/csv"
)

# ---------------- DATA QUALITY ----------------
with st.expander("🔍 Data Quality Summary"):
    st.write(f"Rows loaded: **{len(raw)}**")
    st.write(f"Exact duplicate rows: **{int(raw.duplicated().sum())}**")
    st.write("Missing values by column:")

    missing_values = (
        raw.isna()
        .sum()
        .rename("missing_values")
        .reset_index()
    )

    missing_values.columns = ["column", "missing_values"]

    st.dataframe(
        missing_values,
        use_container_width=True,
        hide_index=True
    )

# ---------------- FOOTER ----------------
st.divider()

st.caption(
    "JobLens | Portfolio Demo | Sample records are illustrative, "
    "not live job-market statistics. Use a dated, reliable dataset "
    "before drawing real-world conclusions."
)
