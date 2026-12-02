"""
AI Resume Analyzer
------------------
A beginner-friendly Streamlit app that compares a resume with a job
description using simple text matching (no paid APIs needed).

Run it with:  streamlit run app.py
"""

import html
import re

import streamlit as st

# ---------------------------------------------------------------
# 1. DATA: skills the app knows about
# Format:  category -> { skill name: [other names for the same skill] }
# ---------------------------------------------------------------
SKILLS = {
    "Programming": {
        "python": [], "java": [], "javascript": ["js"], "typescript": [],
        "c++": ["cpp"], "c#": [], "sql": [], "php": [], "kotlin": [],
        "swift": [], "bash": [],
    },
    "Web Development": {
        "html": [], "css": [], "react": ["reactjs", "react.js"],
        "node.js": ["nodejs", "node js"], "django": [], "flask": [],
        "fastapi": [], "rest api": ["rest apis", "restful"], "tailwind": [],
    },
    "Data & AI": {
        "machine learning": ["ml"], "deep learning": [],
        "nlp": ["natural language processing"], "computer vision": [],
        "pandas": [], "numpy": [], "scikit-learn": ["sklearn"],
        "tensorflow": [], "pytorch": [], "matplotlib": [],
        "data analysis": ["data analytics"], "data visualization": [],
        "statistics": [], "power bi": ["powerbi"], "tableau": [],
        "excel": [], "streamlit": [],
    },
    "Databases": {
        "mysql": [], "postgresql": ["postgres"], "mongodb": [],
        "sqlite": [], "redis": [],
    },
    "Cloud & Tools": {
        "git": [], "github": [], "docker": [], "kubernetes": [],
        "aws": ["amazon web services"], "azure": [], "gcp": ["google cloud"],
        "linux": [], "ci/cd": ["cicd"], "jira": [], "postman": [],
    },
    "Soft Skills": {
        "communication": [], "teamwork": ["team player", "collaboration"],
        "leadership": [], "problem solving": ["problem-solving"],
        "time management": [], "critical thinking": [], "adaptability": [],
    },
}

# Nicer spelling for display (anything not listed here is just capitalised)
DISPLAY = {
    "sql": "SQL", "html": "HTML", "css": "CSS", "nlp": "NLP", "php": "PHP",
    "aws": "AWS", "gcp": "GCP", "ci/cd": "CI/CD", "rest api": "REST API",
    "power bi": "Power BI", "github": "GitHub", "mysql": "MySQL",
    "postgresql": "PostgreSQL", "mongodb": "MongoDB", "pytorch": "PyTorch",
    "tensorflow": "TensorFlow", "fastapi": "FastAPI", "javascript": "JavaScript",
    "typescript": "TypeScript", "sqlite": "SQLite",
}

LEARNING_TIPS = {
    "Programming": "Practise with small exercises on free sites like freeCodeCamp or HackerRank.",
    "Web Development": "Build a small project (a portfolio page or a simple app) to practise.",
    "Data & AI": "Follow a free course (Kaggle Learn is great) and try a mini dataset project.",
    "Databases": "Install a free database and practise writing queries on sample data.",
    "Cloud & Tools": "Use the free tier or official beginner tutorials and try one hands-on lab.",
    "Soft Skills": "Add a real example from a project or teamwork experience to your resume.",
}

ACTION_VERBS = [
    "built", "developed", "created", "designed", "led", "managed", "improved",
    "implemented", "analyzed", "launched", "optimized", "automated", "delivered",
]

SECTIONS = {
    "a Summary or Objective": ["summary", "objective", "profile"],
    "an Experience section": ["experience", "internship", "work history"],
    "an Education section": ["education", "degree", "university", "college"],
    "a Projects section": ["project"],
    "a Skills section": ["skills"],
}

SAMPLE_RESUME = """Aarav Sharma | aarav@email.com | linkedin.com/in/aarav

Summary
Computer science student who enjoys building data projects.

Skills
Python, SQL, Pandas, NumPy, HTML, CSS, Git, Excel, communication, teamwork

Projects
Built a sales dashboard with Python and Pandas that analyzed 10,000 records.
Developed a simple website using HTML and CSS.

Education
B.Tech in Computer Science, 2025"""

SAMPLE_JOB = """We are hiring a Junior Data Scientist.
Requirements: Python, SQL, Pandas, Machine Learning, Scikit-learn,
Data Visualization, Tableau, Git, Docker, statistics and strong communication.
Experience with AWS is a plus."""

# ---------------------------------------------------------------
# 2. STYLE: custom CSS (blue + purple accents, white background)
# ---------------------------------------------------------------
CSS = """
<style>
.block-container {padding-top: 1.5rem; max-width: 1100px;}
.hero {background: linear-gradient(135deg, #3B6CF6, #7C4DFF); color: white;
       padding: 28px 24px; border-radius: 18px; margin-bottom: 18px;}
.hero h1 {color: white; margin: 0; font-size: 2rem;}
.hero p {margin: 6px 0 0; opacity: 0.92;}
.card {background: #FFFFFF; border: 1px solid #E4E8FF; border-radius: 16px;
       padding: 18px 20px; margin-bottom: 16px;
       box-shadow: 0 4px 14px rgba(80, 90, 220, 0.08);}
.card h4 {margin: 0 0 12px; color: #2B2F8F;}
.card ul {margin: 0; padding-left: 20px;}
.card li {margin-bottom: 6px; color: #333758;}
.ring {width: 140px; height: 140px; border-radius: 50%; margin: 6px auto;
       display: grid; place-items: center;}
.ring-in {width: 108px; height: 108px; border-radius: 50%; background: #fff;
          display: grid; place-items: center; font-size: 1.9rem;
          font-weight: 800; color: #4A3FD9;}
.label {text-align: center; font-weight: 600; color: #4A3FD9;}
.stat {font-size: 2.2rem; font-weight: 800; color: #4A3FD9; margin: 0;}
.muted {color: #70759A; margin: 0;}
.chip {display: inline-block; padding: 5px 12px; margin: 3px 4px 3px 0;
       border-radius: 999px; font-size: 0.85rem; font-weight: 600;}
.chip-good {background: #E6F0FF; color: #1D4ED8;}
.chip-miss {background: #F1E8FF; color: #6D28D9;}
.empty {color: #70759A; font-style: italic;}
</style>
"""

# Build a lookup: every name/alias -> the main skill name
TERM_TO_SKILL = {}
SKILL_CATEGORY = {}
for _category, _skills in SKILLS.items():
    for _skill, _aliases in _skills.items():
        SKILL_CATEGORY[_skill] = _category
        for _name in [_skill] + _aliases:
            TERM_TO_SKILL[_name] = _skill


# ---------------------------------------------------------------
# 3. LOGIC: the analysis functions
# ---------------------------------------------------------------
def find_skills(text):
    """Return the set of known skills that appear in the text."""
    text = text.lower()
    found = set()
    for term, skill in TERM_TO_SKILL.items():
        # The lookarounds make sure we match whole words only,
        # so "java" will not match inside "javascript".
        pattern = r"(?<![a-z0-9+#])" + re.escape(term) + r"(?![a-z0-9+#])"
        if re.search(pattern, text):
            found.add(skill)
    return found


def analyze(resume, job):
    """Compare resume and job description and return the results."""
    job_skills = find_skills(job)
    resume_skills = find_skills(resume)
    matching = job_skills & resume_skills   # in both
    missing = job_skills - resume_skills    # in job only
    score = round(len(matching) / len(job_skills) * 100) if job_skills else 0
    return {
        "job_skills": job_skills,
        "matching": sorted(matching),
        "missing": sorted(missing),
        "score": score,
    }


def get_suggestions(resume, result):
    """Create a list of simple tips to improve the resume."""
    tips = []
    text = resume.lower()
    word_count = len(resume.split())

    if word_count < 150:
        tips.append("Your resume is quite short. Add more detail about projects and achievements.")
    elif word_count > 900:
        tips.append("Your resume is long. Try to keep it focused, ideally one or two pages.")

    for name, keywords in SECTIONS.items():
        if not any(word in text for word in keywords):
            tips.append(f"Consider adding {name}.")

    if not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", resume):
        tips.append("Add a professional email address so recruiters can contact you.")

    if not re.search(r"\d", resume):
        tips.append("Add numbers to show impact (for example: 'analyzed 10,000 records').")

    verbs_used = sum(1 for verb in ACTION_VERBS if re.search(rf"\b{verb}\b", text))
    if verbs_used < 3:
        tips.append("Start bullet points with action verbs like built, developed, or improved.")

    if result["missing"]:
        top = ", ".join(DISPLAY.get(s, s.title()) for s in result["missing"][:3])
        tips.append(f"If you truly have experience with {top}, mention it clearly in your resume.")

    if result["score"] >= 75 and len(tips) <= 1:
        tips.append("Great match! Double-check spelling and formatting before applying.")
    return tips


def pretty(skill):
    """Return a nicely written skill name."""
    if skill in DISPLAY:
        return DISPLAY[skill]
    return " ".join(w[:1].upper() + w[1:] for w in skill.split())


# ---------------------------------------------------------------
# 4. UI helpers: small functions that build HTML
# ---------------------------------------------------------------
def card(title, body):
    return f'<div class="card"><h4>{title}</h4>{body}</div>'


def chips(skills, css_class, empty_message):
    if not skills:
        return f'<p class="empty">{empty_message}</p>'
    return "".join(
        f'<span class="chip {css_class}">{html.escape(pretty(s))}</span>' for s in skills
    )


def bullet_list(items):
    return "<ul>" + "".join(f"<li>{html.escape(i)}</li>" for i in items) + "</ul>"


def show_results(resume, result):
    score = result["score"]
    if score >= 75:
        verdict = "Excellent match"
    elif score >= 50:
        verdict = "Good match"
    else:
        verdict = "Needs improvement"

    # Row 1: score + three small stats
    c1, c2, c3, c4 = st.columns([1.3, 1, 1, 1])
    with c1:
        ring = (
            f'<div class="ring" style="background: conic-gradient(#6C4CF1 {score}%, #E4E8FF 0);">'
            f'<div class="ring-in">{score}%</div></div>'
            f'<div class="label">{verdict}</div>'
        )
        st.markdown(card("Match Score", ring), unsafe_allow_html=True)
    stats = [
        (c2, len(result["job_skills"]), "Skills in job"),
        (c3, len(result["matching"]), "Skills matched"),
        (c4, len(result["missing"]), "Skills missing"),
    ]
    for column, number, label in stats:
        with column:
            body = f'<p class="stat">{number}</p><p class="muted">{label}</p>'
            st.markdown(card("&nbsp;", body), unsafe_allow_html=True)

    # Row 2: matching and missing skills
    left, right = st.columns(2)
    with left:
        body = chips(result["matching"], "chip-good", "No matching skills found yet.")
        st.markdown(card("✅ Matching Skills", body), unsafe_allow_html=True)
    with right:
        body = chips(result["missing"], "chip-miss", "Nothing missing. Nice work!")
        st.markdown(card("⚠️ Missing Skills", body), unsafe_allow_html=True)

    # Row 3: suggestions and learning plan
    left, right = st.columns(2)
    with left:
        tips = get_suggestions(resume, result)
        body = bullet_list(tips) if tips else '<p class="empty">No suggestions. Looks great!</p>'
        st.markdown(card("💡 Resume Suggestions", body), unsafe_allow_html=True)
    with right:
        if result["missing"]:
            learn = [
                f"{pretty(s)}: {LEARNING_TIPS[SKILL_CATEGORY[s]]}"
                for s in result["missing"][:6]
            ]
            body = bullet_list(learn)
        else:
            body = '<p class="empty">You already cover the skills in this job.</p>'
        st.markdown(card("🎓 Skills to Learn", body), unsafe_allow_html=True)


def load_sample():
    """Fill both text boxes with example text."""
    st.session_state["resume"] = SAMPLE_RESUME
    st.session_state["job"] = SAMPLE_JOB


# ---------------------------------------------------------------
# 5. MAIN: builds the page
# ---------------------------------------------------------------
def main():
    st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        '<div class="hero"><h1>📄 AI Resume Analyzer</h1>'
        "<p>Paste your resume and a job description to see how well they match.</p></div>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Your Resume")
        st.text_area("Resume text", key="resume", height=260,
                     label_visibility="collapsed", placeholder="Paste your resume here...")
    with col2:
        st.markdown("#### Job Description")
        st.text_area("Job description", key="job", height=260,
                     label_visibility="collapsed", placeholder="Paste the job description here...")

    b1, b2, _ = st.columns([1, 1, 2])
    analyze_clicked = b1.button("🔍 Analyze", type="primary", use_container_width=True)
    b2.button("Try sample", on_click=load_sample, use_container_width=True)

    if analyze_clicked:
        resume = st.session_state.get("resume", "").strip()
        job = st.session_state.get("job", "").strip()
        if not resume or not job:
            st.warning("Please paste both your resume and the job description.")
            return
        result = analyze(resume, job)
        if not result["job_skills"]:
            st.info("No known skills were found in the job description. Try a more detailed one.")
            return
        st.markdown("---")
        show_results(resume, result)


if __name__ == "__main__":
    main()
