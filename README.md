# Job Search Intelligence

A privacy-conscious job-search analytics workspace that combines application tracking, business intelligence, and Gemini-powered career strategy support.

Built as a portfolio project to demonstrate how operational thinking, BI, and generative AI can turn fragmented job-application data into clear, actionable decisions.

> The public dataset is anonymised and designed for portfolio demonstration. Personal workspace edits, notes, follow-up dates, and API credentials remain local.

## Product overview

Job Search Intelligence helps a job seeker answer four practical questions:

1. What is the current state of my application pipeline?
2. Which channels and role categories are producing the strongest interview conversion?
3. Which applications need follow-up now?
4. What should I change in my job-search strategy next?

The dashboard analyses a cleaned portfolio dataset of **1,219 Germany-based job applications** and separates explainable BI calculations from AI-generated guidance.

## Features

### Overview

- Product-style KPI overview for total applications, interview rate, active applications, and offers
- Application pipeline showing conversion from applied roles to interviews and offers
- Rule-based **Next Best Actions** based on the filtered application data
- Monthly application activity grouped by current outcome
- Work-arrangement distribution and top-city application volume
- Global filters for date range, role category, and application source

### Insights

- Interview-rate analysis by application source/channel
- Interview-rate analysis by role category
- Minimum sample-size thresholds to reduce misleading conclusions from very small groups
- Explainable, deterministic observations calculated directly from the filtered dataset
- Comparison of tailored versus standard application materials when sufficient data is available

### Applications workspace

- Searchable application workspace for company, role, city, category, and source
- Editable workflow fields for:
  - Application status
  - Priority
  - Next action
  - Follow-up date
  - Notes
  - CV version
  - Job URL
- A separate local workspace file preserves edits without overwriting the cleaned source dataset
- Follow-up queue for pending or interview-stage applications with due or overdue follow-up dates

### AI Career Coach

- **Strategy Summary:** Generates a concise English strategy memo from the currently filtered aggregate statistics
- **Ask about your data:** Multi-turn Gemini chat for questions such as:
  - “Which channel should I prioritise next month?”
  - “What does my interview rate suggest I should change?”
  - “Which role category is currently performing best?”
- Session-based chat history during a dashboard session
- Retry handling for temporary Gemini capacity errors

## Privacy and data design

The project uses a deliberate separation between public portfolio data and private working data.

| Data layer | Purpose | Included in GitHub? |
|---|---|---:|
| `job_applications_clean.csv` | Cleaned and anonymised portfolio dataset used for dashboard analysis | Yes |
| `job_applications_workspace.csv` | Local workflow edits, priorities, notes, follow-up dates, and CV versions | No |
| `.streamlit/secrets.toml` | Local Gemini API key | No |
| `app_backup.py` | Local development backup | No |

The workspace CSV, secrets file, and local backup are protected through `.gitignore`.

For AI features, Gemini receives **aggregated statistics only**. The app does not send row-level application records, personal notes, company-specific follow-up notes, or private workspace data to the LLM.

## Data preparation

The source application tracker was cleaned and transformed before analysis:

- Standardised inconsistent application-status labels
- Normalised date formats
- Removed private notes and non-portfolio application records
- Derived role categories from job titles
- Added structured indicators for interview outcomes, offers, source channels, tailored materials, city, and work arrangement
- Created a separate editable workspace layer for ongoing application management

## Tech stack

| Area | Tools |
|---|---|
| Data cleaning and analysis | Python, pandas |
| Dashboard framework | Streamlit |
| Data visualisation | Plotly |
| Generative AI | Google Gemini API via `google-genai` |
| Local data persistence | CSV workspace layer |
| Version control | Git and GitHub |

## Project structure

```text
job-search-bi-dashboard/
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml              # Local only; ignored by Git
├── app.py                        # Streamlit application
├── job_applications_clean.csv    # Cleaned portfolio dataset
├── job_applications_workspace.csv # Local only; ignored by Git
├── requirements.txt
├── secrets_template.toml
├── .gitignore
└── README.md
```

## Run locally

### 1. Clone the repository

```bash
git clone [https://github.com/yangfenlu/job-search-bi-dashboard.git](https://github.com/yangfenlu/job-search-bi-dashboard.git)
cd job-search-bi-dashboard
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Gemini locally

Create `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your-gemini-api-key"
```

The application remains usable without an API key; only the AI Career Coach will show a configuration message.

### 5. Start the dashboard

```bash
streamlit run app.py
```

Then open the local URL shown in the terminal, normally:

```text
http://localhost:8501
```

## Key implementation decisions

- **BI before AI:** Core metrics, charts, funnel calculations, and rule-based observations are deterministic and traceable to the dataset.
- **AI as an interpretation layer:** Gemini helps translate aggregate results into strategy recommendations rather than replacing analytical calculations.
- **Local-first personal workflow:** Editable application notes and follow-up data are saved locally in a separate workspace file.
- **Privacy by design:** Private workspace details and API credentials are excluded from version control, while AI prompts use aggregates rather than raw records.
- **Portfolio-friendly design:** The interface uses a light, low-distraction visual system with English UI copy and clear information hierarchy.

## Future improvements

- Add an in-app form for creating a new application without editing the source file
- Add human-readable due labels such as `Today` and `Overdue by 2 days` in the Follow-up Queue
- Add application detail views with status history and richer activity notes
- Add AI-assisted follow-up email drafts with user-controlled data sharing
- Add job-fit explanations based on role requirements and user-defined criteria
- Add screenshot assets and a deployed public demo using anonymised sample data

## Author

Built by [yangfenlu](https://github.com/yangfenlu) as a portfolio project exploring the intersection of job-search operations, business intelligence, and AI-assisted decision support.