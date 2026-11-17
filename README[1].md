# JobLens — Job Market & Salary Intelligence

A beginner-friendly, deployable Data Analytics portfolio project built with Python, Pandas, Plotly, and Streamlit.

## Features
- CSV upload
- Job-posting, company, location, and salary KPIs
- Filters by job title, location, and experience level
- Salary comparison, location posting counts, and skill frequency charts
- Filtered CSV download
- Data quality summary (duplicates and missing values)

## Important data note
`data/sample_jobs.csv` contains **illustrative sample records**, not verified current job-market data. Do not present its salary figures as real market statistics. Replace it with a reliable dataset and document its source and collection date for portfolio use.

## Run locally
1. Install Python 3.10+ from https://www.python.org/downloads/ (on Windows, tick **Add python.exe to PATH** during installation).
2. Open Command Prompt in this folder.
3. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```
4. Activate it on Windows:
   ```bash
   .venv\Scripts\activate
   ```
5. Install libraries:
   ```bash
   python -m pip install -r requirements.txt
   ```
6. Start the app:
   ```bash
   python -m streamlit run app.py
   ```

## CSV format
The uploaded CSV needs these columns:
`job_title, company, location, experience_level, salary_min_inr, salary_max_inr, skills`

Use numeric salary values in INR. Put skills in one column separated by commas, e.g. `SQL, Python, Excel`.

## Deploy on Streamlit Community Cloud
1. Create a GitHub repository and upload `app.py`, `requirements.txt`, `README.md`, and the `data/` folder.
2. Sign in to Streamlit Community Cloud using GitHub.
3. Create an app, select your repository, branch, and `app.py` as the main file.
4. Deploy. Check the app logs if deployment reports an error.

Hosting policies and free-tier availability may change. Do not upload private, confidential, or employer-owned internship data without permission.
