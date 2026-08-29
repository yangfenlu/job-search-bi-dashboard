# Job Search BI + AI Dashboard

An interactive BI dashboard that turns a personal job-application tracker into actionable job-search strategy insights.

**Live demo:** Add your Streamlit deployment URL here after deployment.

## Project goal

This portfolio project demonstrates how I combine operational thinking, business intelligence, and generative AI to turn raw tracking data into more informed decisions.

The dashboard analyzes **1,219 Germany-based job applications** and helps answer questions such as:

- Which sourcing channels generate the strongest interview conversion?
- Which role categories are most aligned with my experience?
- What does the application-to-interview-to-offer funnel reveal?
- Where should I focus follow-up and networking effort?

## Features

### BI layer

- KPI overview: total applications, interview rate, offers, pending applications, and weekly application volume
- Application trends by month and recruitment outcome
- Application funnel: Applied → Interview → Offer
- Channel effectiveness: interview conversion by sourcing channel
- Role-category effectiveness: comparative interview conversion by job family
- Work arrangement and target-city distribution
- Interactive filters for date, role category, and application source
- Rule-based, explainable strategy insights calculated directly from the data

### AI layer

- **AI Strategy Summary:** Gemini generates a concise strategy memo from the filtered, aggregated dashboard statistics
- **Ask AI about your data:** A natural-language Q&A interface for questions such as “Which channel should I focus on next month?”
- **Privacy-by-design approach:** Gemini receives aggregated statistics only; no row-level application records or personal notes are sent to the LLM

## Tech stack

| Area | Tools |
|---|---|
| Data cleaning and analysis | Python, pandas |
| Interactive dashboard | Streamlit |
| Data visualisation | Plotly |
| Generative AI | Google Gemini API (`google-genai`) |
| Deployment | Streamlit Community Cloud |
| Version control | Git and GitHub |

## Data preparation

The original personal application tracker was cleaned and transformed before analysis:

- Standardized inconsistent application-status labels
- Normalized irregular date formats
- Removed personal notes and Taiwan application entries for the public portfolio dataset
- Derived role categories from job titles
- Added structured indicators for interview outcomes, job-source channel, tailored materials, referral/recruiter outreach, target city, and work arrangement

## Run locally

```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
cd YOUR-REPOSITORY
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a local file at `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your-gemini-api-key"
```

Then start the dashboard:

```bash
streamlit run app.py
```

## Security

The Gemini API key is stored in `.streamlit/secrets.toml`, which is excluded from the repository through `.gitignore`. Do not commit API keys or credentials.

## Future improvements

- LLM-assisted job-title classification
- Automated extraction of structured recruitment milestones from private notes
- Follow-up prioritization based on application age and role fit
- Model-based recommendations based on historical conversion patterns
