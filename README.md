# SkillPath Navigator — Career Readiness Intelligence

A Streamlit final-year project prototype for competency-based career exploration, skill assessment, gap analytics, learning roadmap planning, evidence portfolio tracking and readiness reporting.

## Features
- Interactive career explorer with role competency profiles
- Self-assessment scale (1–5) for technical and transferable skills
- Readiness index and role-specific skill gap analysis
- Priority-based 8-week learning roadmap
- Evidence portfolio for projects, certifications and labs
- Downloadable CSV and JSON reports
- Dark, responsive dashboard styling and interactive Plotly charts
- Self-contained sample data in Python to avoid malformed CSV startup errors

## Run locally (Windows PowerShell)
```powershell
py -3.11 -m venv venv
.env\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

If `py -3.11` does not work but Python 3.11 is installed, use the full Python 3.11 executable path:
```powershell
& "C:\Path\To\Python311\python.exe" -m venv venv
```

## Deploy with GitHub + Streamlit Community Cloud
1. Extract this ZIP.
2. Create a new GitHub repository.
3. Upload the contents of this folder (the `app.py`, `requirements.txt`, `.streamlit` folder and `README.md` should be at repository root).
4. In Streamlit Community Cloud, create an app from that repository.
5. Set main file path to `app.py` and deploy.

## Important
- This is a project prototype with synthetic role competency targets and indicative salary bands. Update them using documented sources for your final report.
- Readiness values are self-reported educational indicators, not validated hiring predictions.
- Session data is kept in Streamlit session state and resets when the session restarts. Export the profile/report to retain a copy.
