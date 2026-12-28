# AI Mock Interviewer

[![CI](https://github.com/RajamuruganMani/AI-Interviewer/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/RajamuruganMani/AI-Interviewer/actions/workflows/ci.yml)

An in-memory Streamlit MVP for personalised mock interviews with Groq and an optional Beyond Presence avatar integration.

## Setup

Requires Python 3.10+.

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
python -m streamlit run app.py
```

Using `python -m streamlit` works even when the `streamlit` command is not on
PowerShell's `PATH`. If dependencies are already installed for the active
interpreter, run `python -m streamlit run app.py` directly.

For Streamlit Cloud, use `app.py` as the application entry point. The checked-in
`.streamlit/config.toml` starts Streamlit headlessly on port `8501` and binds
to `0.0.0.0` for the platform health check. Keep credentials in the hosting
platform's secret/environment settings; `.env` and `.streamlit/secrets.toml`
are excluded from version control.

For Streamlit secrets, create `.streamlit/secrets.toml`:

```toml
GROQ_API_KEY = ""
GROQ_MODEL = "llama-3.3-70b-versatile"
BEYOND_PRESENCE_API_KEY = ""
BEYOND_PRESENCE_AGENT_ID = ""
MAX_QUESTIONS = "8"
MAX_VIDEO_MINUTES = "20"
```

The app uses a local deterministic/demo fallback when Groq is not configured, so setup and text flows remain usable. The provider fallback is not a substitute for real scoring.

## Usage

1. Enter a name, select a target role (or choose Other and type one), upload a PDF, DOCX or TXT resume under 5 MB, and choose text or video.
2. Select **Start interview** to prepare the interview and go directly to the chosen mode.
3. In text mode, answer the questions to receive an overall score, skill breakdown, per-question feedback, and a downloadable PDF report. If a Demo session uses the exact `demo` testing marker for any answer, the result is labeled General Testing Outcome and no report is generated. Video mode opens a three-minute live interview with the configured managed agent and does not produce an app score or report.

The application opens with a responsive landing page. Create an account or log
in to use the interview dashboard; use **Try Demo** to access it immediately
without an account. The dashboard's **Home** button returns to the landing
page; both use Streamlit page navigation so browser Back/Forward can follow the
page changes while retaining session state.

Create an account from the landing page to access the interview dashboard.
Accounts are stored locally in `data/accounts.sqlite3`, with passwords stored
as salted PBKDF2 hashes. The database is excluded from version control. Use
**Try Demo** on the landing or login page to open the dashboard without an
account; demo sessions use the same interview flow.

Resume analysis is performed internally to personalise questions; there is no profile review screen. Video mode embeds the configured Beyond Presence Managed Agent using `BEYOND_PRESENCE_AGENT_ID` from `.env` or Streamlit secrets. Its conversation runs independently and is not transcribed or scored by the app. Provider API keys remain server-side.

## Architecture

- `app.py`: landing-page entry point.
- `pages/dashboard.py`: dashboard page and existing interview screen routing.
- `components/landing_page.py`: landing-page content and dashboard navigation.
- `assets/css/`: landing and shared application styles.
- `views/`: setup, review, mode, interview and report screens.
- `services/`: resume parsing, Groq, interview state, avatar, evaluation and reporting.
- `models/`: Pydantic data contracts.
- `prompts/`: provider prompt templates.
- `utils/`: validation and session helpers.

## Testing

```powershell
pytest -q
```

## Limitations

- State is held only in Streamlit memory and is lost on server restart.
- No raw audio/video recording is performed.
- Beyond Presence must have a valid Managed Agent ID configured, and the candidate's browser must allow camera and microphone access.
- Groq model availability, pricing and quotas are account-specific.
- Coaching scores are estimates and not hiring decisions.
