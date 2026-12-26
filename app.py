import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="JobLens | Job Market Intelligence", page_icon="📊", layout="wide")

st.title("📊 JobLens")
st.subheader("Job Market & Salary Intelligence Dashboard")
st.caption("Explore job postings, salary patterns, locations, and in-demand skills.")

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

# Make a sample-data-compatible schema and safely handle missing columns.
required = ["job_title", "company", "location", "experience_level", "salary_min_inr", "salary_max_inr", "skills"]
missing = [c for c in required if c not in df.columns]
if missing:
    st.warning("Your CSV is missing columns needed for all dashboard charts: " + ", ".join(missing))
    st.info("Use the sample CSV format shown in the README, or upload the included sample_jobs.csv.")
    st.dataframe(df.head(10), use_container_width=True)
    st.stop()

for col in ["salary_min_inr", "salary_max_inr"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
df["salary_mid_inr"] = df[["salary_min_inr", "salary_max_inr"]].mean(axis=1)
df["location"] = df["location"].fillna("Unknown")
df["job_title"] = df["job_title"].fillna("Unknown")
df["experience_level"] = df["experience_level"].fillna("Unknown")
df["skills"] = df["skills"].fillna("")

with st.sidebar:
    st.header("Filters")
    titles = sorted(df["job_title"].dropna().unique().tolist())
    selected_titles = st.multiselect("Job title", titles, default=titles)
    locations = sorted(df["location"].dropna().unique().tolist())
    selected_locations = st.multiselect("Location", locations, default=locations)
    levels = sorted(df["experience_level"].dropna().unique().tolist())
    selected_levels = st.multiselect("Experience level", levels, default=levels)

filtered = df[
    df["job_title"].isin(selected_titles)
    & df["location"].isin(selected_locations)
    & df["experience_level"].isin(selected_levels)
].copy()

if filtered.empty:
    st.warning("No rows match those filters. Change the selections in the sidebar.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Job postings", f"{len(filtered):,}")
c2.metric("Unique companies", f"{filtered['company'].nunique():,}")
valid_salary = filtered["salary_mid_inr"].dropna()
c3.metric("Median salary midpoint", f"₹{valid_salary.median():,.0f}" if not valid_salary.empty else "N/A")
c4.metric("Locations", f"{filtered['location'].nunique():,}")

left, right = st.columns(2)
with left:
    salary_df = filtered.dropna(subset=["salary_mid_inr"])
    if not salary_df.empty:
        salary_by_role = salary_df.groupby("job_title", as_index=False)["salary_mid_inr"].median().sort_values("salary_mid_inr", ascending=False)
        fig = px.bar(salary_by_role, x="job_title", y="salary_mid_inr", title="Median salary midpoint by job title",
                     labels={"job_title": "Job title", "salary_mid_inr": "Salary midpoint (INR)"})
        fig.update_layout(xaxis_tickangle=-25)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No usable salary values in the selected data.")

with right:
    loc_counts = filtered["location"].value_counts().rename_axis("location").reset_index(name="postings")
    fig = px.bar(loc_counts, x="location", y="postings", title="Job postings by location",
                 labels={"location": "Location", "postings": "Postings"})
    fig.update_layout(xaxis_tickangle=-25)
    st.plotly_chart(fig, use_container_width=True)

# Split comma-separated skill lists into individual skill rows.
skill_rows = []
for _, row in filtered.iterrows():
    for skill in str(row["skills"]).split(","):
        skill = skill.strip()
        if skill:
            skill_rows.append({"skill": skill})
if skill_rows:
    skill_counts = pd.DataFrame(skill_rows)["skill"].value_counts().head(12).rename_axis("skill").reset_index(name="mentions")
    fig = px.bar(skill_counts.sort_values("mentions"), x="mentions", y="skill", orientation="h",
                 title="Most frequently listed skills", labels={"mentions": "Mentions", "skill": "Skill"})
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Filtered job postings")
display_cols = ["job_title", "company", "location", "experience_level", "salary_min_inr", "salary_max_inr", "skills"]
st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)

csv_bytes = filtered[display_cols].to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Download filtered data as CSV", data=csv_bytes, file_name="joblens_filtered_jobs.csv", mime="text/csv")

with st.expander("Data quality summary"):
    st.write(f"Rows loaded: **{len(raw)}**")
    st.write(f"Exact duplicate rows: **{int(raw.duplicated().sum())}**")
    st.write("Missing values by column:")
    missing_values = raw.isna().sum().rename("missing_values").reset_index()
missing_values.columns = ["column", "missing_values"]

st.dataframe(missing_values, use_container_width=True, hide_index=True)

st.caption("Portfolio demo: sample records are illustrative, not live job-market statistics. Replace them with a dated, reliable dataset before drawing real-world conclusions.")
