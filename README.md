# 📄 AI Resume Analyzer

🔗 **Live app:** https://resume-analyzer-ystflnfpcbd6sttygssfhb.streamlit.app/

A beginner-friendly web app built with **Python** and **Streamlit** that compares a resume with a job description. It uses simple text analysis, so no paid APIs are needed.

## Features
- Paste a resume and a job description
- Match percentage score
- Matching skills and missing skills
- Tips to improve the resume
- Skills to learn next
- Responsive design with blue and purple accents

## How it works
1. The app has a list of known skills grouped by category.
2. It finds which skills appear in the resume and in the job description.
3. Score = matching skills ÷ skills in the job × 100.
4. Simple rules create resume tips and a learning list.

## Project files
- `app.py`: the whole application
- `requirements.txt`: libraries needed
- `.streamlit/config.toml`: light theme and colours

## Deployment
This app was built and deployed using only a phone:
1. Code stored in this GitHub repository.
2. Deployed for free on Streamlit Community Cloud (main file: `app.py`).
3. Any change committed here updates the live app automatically.

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```

## Limitations
The app only recognises skills from its built-in list and matches words, not meaning.
