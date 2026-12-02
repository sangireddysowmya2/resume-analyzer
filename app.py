"""
CareerPilot: AI Career Preparation Platform
-------------------------------------------
This file adds a menu and new pages around your existing Resume
Analyzer (which now lives in resume_tool.py and is unchanged).
"""

import random
from datetime import date
from urllib.parse import quote_plus

import streamlit as st

import resume_tool as rt

PAGES = ["Home", "Dashboard", "Resume Analyzer & Job Match", "Jobs", "Mock Interviews",
         "Interview Questions", "Skill Gap Analyzer", "Progress Tracker",
         "Expiry Detection", "Profile & Settings"]

# role: (skills needed in priority order, typical eligibility note)
ROLES = {
    "Data Analyst": (["sql", "excel", "python", "pandas", "data visualization", "statistics",
                      "tableau", "power bi", "communication"],
                     "Often: any degree with data skills. Freshers usually need SQL and Excel."),
    "Python Developer": (["python", "git", "sql", "flask", "django", "rest api", "problem solving"],
                         "Often: B.Tech/BCA or equal, with Python projects."),
    "Web Developer": (["html", "css", "javascript", "git", "react", "node.js", "rest api", "teamwork"],
                      "Often: degree or a strong project portfolio."),
    "ML Engineer": (["python", "numpy", "pandas", "statistics", "machine learning", "scikit-learn",
                     "deep learning", "tensorflow", "pytorch"],
                    "Often: B.Tech/M.Tech or equal, with ML projects."),
    "Java Developer": (["java", "sql", "git", "mysql", "rest api", "problem solving"],
                       "Often: B.Tech/BCA or equal, with Java projects."),
}

# (topic, level, question, model answer, keywords used for mock scoring)
QUESTIONS = [
    ("Python", "Easy", "What is the difference between a list and a tuple?",
     "A list is mutable (can be changed). A tuple is immutable. Tuples are slightly faster and can be dictionary keys.",
     ["mutable", "immutable", "tuple", "list"]),
    ("Python", "Medium", "What is a decorator?",
     "A function that wraps another function to add behaviour without changing its code. It is applied with @name.",
     ["function", "wrap", "add", "without"]),
    ("SQL", "Easy", "What is the difference between WHERE and HAVING?",
     "WHERE filters rows before grouping. HAVING filters groups after GROUP BY.",
     ["rows", "group", "before", "after"]),
    ("SQL", "Medium", "Explain INNER JOIN vs LEFT JOIN.",
     "INNER JOIN returns only matching rows from both tables. LEFT JOIN returns all rows from the left table plus matches (NULL when none).",
     ["matching", "left", "null", "all rows"]),
    ("Java", "Easy", "What is the difference between JDK, JRE and JVM?",
     "The JVM runs bytecode. The JRE is the JVM plus libraries to run programs. The JDK is the JRE plus tools (like the compiler) to develop.",
     ["jvm", "jre", "jdk", "compiler"]),
    ("Java", "Medium", "Abstract class vs interface?",
     "An abstract class can hold state and partial code. An interface is a contract that classes implement, and a class can implement many interfaces.",
     ["abstract", "interface", "implement", "multiple"]),
    ("DSA", "Easy", "What is the time complexity of binary search and why?",
     "O(log n), because every step halves the search range of a sorted array.",
     ["log", "sorted", "half", "o("]),
    ("DSA", "Medium", "What is the difference between a stack and a queue?",
     "A stack is LIFO (last in, first out). A queue is FIFO (first in, first out).",
     ["lifo", "fifo", "last", "first"]),
    ("AI/ML", "Easy", "What is overfitting and how can you reduce it?",
     "The model learns noise in the training data and does badly on new data. Reduce it with more data, regularization, simpler models or cross-validation.",
     ["training", "new data", "regularization", "cross-validation"]),
    ("AI/ML", "Medium", "Supervised vs unsupervised learning?",
     "Supervised learning uses labelled data to predict outcomes. Unsupervised learning finds patterns in data without labels, for example clustering.",
     ["label", "predict", "clustering", "pattern"]),
    ("HR", "Easy", "Tell me about yourself.",
     "Give a short story: your background, key skills or projects, and why you want this role. About one minute.",
     ["project", "skills", "role", "learn"]),
    ("HR", "Medium", "Why should we hire you?",
     "Link your skills and projects to the job needs and show you are keen to learn and contribute.",
     ["skills", "project", "team", "learn"]),
    ("Behavioral", "Medium", "Describe a challenge you faced in a team project.",
     "Use the STAR method: Situation, Task, Action, Result. Focus on what you did and what you learned.",
     ["team", "challenge", "result", "learn"]),
    ("Behavioral", "Medium", "Tell me about a time you made a mistake.",
     "Own the mistake, explain how you fixed it, and say what you changed to avoid it next time.",
     ["mistake", "fixed", "learn", "next time"]),
]
from questions import MORE
QUESTIONS += MORE

# ---------------- helpers ----------------
def init():
    defaults = {"page": "Home", "history": [], "activity": [], "mock_scores": [],
                "learned": [], "docs": [], "mock_q": None,
                "profile": {"name": "", "email": "", "interests": "",
                            "role": "Data Analyst", "skills": ""}}
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def log(message):
    st.session_state["activity"].append(f"{date.today().isoformat()}: {message}")


def go(page):
    st.session_state["page"] = page


def my_skills():
    history = st.session_state["history"]
    skills = set(history[-1]["skills"]) if history else set()
    return skills | rt.find_skills(st.session_state["profile"]["skills"])


def overall_progress():
    parts = [min(len(st.session_state["history"]), 3) / 3,
             min(len(st.session_state["mock_scores"]), 5) / 5,
             min(len(st.session_state["learned"]), 5) / 5]
    return round(100 * sum(parts) / 3)


def score_answer(answer, keywords):
    text = answer.lower()
    hit = [k for k in keywords if k in text]
    miss = [k for k in keywords if k not in text]
    length = min(len(answer.split()) / 40, 1)
    return round(70 * len(hit) / len(keywords) + 30 * length), hit, miss


def days_left(expiry):
    return (expiry - date.today()).days


def role_match(role, skills):
    need = ROLES[role][0]
    return round(100 * len([s for s in need if s in skills]) / len(need))


# Track every analysis made in the existing Resume Analyzer
if not getattr(rt.analyze, "_tracked", False):
    _original_analyze = rt.analyze

    def _tracked_analyze(resume, job):
        result = _original_analyze(resume, job)
        st.session_state["history"].append({
            "score": result["score"], "matching": result["matching"],
            "missing": result["missing"], "skills": sorted(rt.find_skills(resume))})
        log(f"Analyzed a resume ({result['score']}% match)")
        return result

    _tracked_analyze._tracked = True
    rt.analyze = _tracked_analyze


# ---------------- pages ----------------
def page_home():
    st.markdown('<div class="hero"><h1>🎯 CareerPilot</h1><p>Your career preparation platform: '
                'analyze your resume, match jobs, close skill gaps and practise interviews.</p></div>',
                unsafe_allow_html=True)
    st.markdown("### Welcome 👋")
    st.write("Start by analyzing your resume, then explore jobs, skills to learn and mock interviews.")
    st.button("🚀 Get Started", type="primary", on_click=go, args=("Resume Analyzer & Job Match",))
    features = [("📄 Resume Analyzer", "Upload a PDF or DOCX, compare with a job, get a score and tips."),
                ("💼 Jobs", "Role suggestions from your skills, plus real job search links."),
                ("🎤 Mock Interviews", "Practise HR, technical and behavioral questions."),
                ("📚 Question Bank", "Questions with answers by topic and difficulty."),
                ("🧭 Skill Gap", "See what to learn for your target role."),
                ("⏰ Expiry Alerts", "Track documents and their expiry dates.")]
    columns = st.columns(3)
    for i, (title, text) in enumerate(features):
        with columns[i % 3]:
            st.markdown(rt.card(title, f'<p class="muted">{text}</p>'), unsafe_allow_html=True)
            st.button("Open", key=f"open_{i}", on_click=go, args=(PAGES[[2, 3, 4, 5, 6, 8][i]],))

def page_dashboard():
    st.header("📊 Dashboard")
    history = st.session_state["history"]
    last = history[-1] if history else None
    c = st.columns(4)
    c[0].metric("Resumes analyzed", len(history))
    c[1].metric("Latest match", f"{last['score']}%" if last else "-")
    c[2].metric("Skills found", len(last["skills"]) if last else 0)
    c[3].metric("Skills missing", len(last["missing"]) if last else 0)
    st.progress(overall_progress() / 100, text=f"Overall preparation: {overall_progress()}%")
    if last:
        left, right = st.columns(2)
        left.markdown(rt.card("✅ Skills identified", rt.chips(last["skills"], "chip-good", "None")), unsafe_allow_html=True)
        right.markdown(rt.card("⚠️ Missing skills", rt.chips(last["missing"], "chip-miss", "None")), unsafe_allow_html=True)
    else:
        st.info("No analysis yet. Open Resume Analyzer & Job Match to start.")
    st.subheader("Recent activity")
    for item in reversed(st.session_state["activity"][-6:]) or ["Nothing yet."]:
        st.write("• " + item)
    st.caption("Your data lasts only while this browser session is open.")


def page_resume():
    # rt.main() sets the page config itself, so we switch that off here
    real = st.set_page_config
    st.set_page_config = lambda *a, **k: None
    try:
        rt.main()
    finally:
        st.set_page_config = real


def page_jobs():
    st.header("💼 Jobs")
    st.info("These are SAMPLE role recommendations based on your skills. They are NOT live vacancies. "
            "Use the search links to see real, current openings.")
    skills = my_skills()
    if not skills:
        st.warning("Analyze a resume or add skills in your profile to get personal recommendations.")
    ranked = sorted(ROLES, key=lambda r: -role_match(r, skills))
    for role in ranked[:3]:
        need = ROLES[role][0]
        body = (f'<p class="muted">Match with your skills: <b>{role_match(role, skills)}%</b></p>'
                f'{rt.chips(need, "chip-good", "")}<p class="muted">{ROLES[role][1]}</p>')
        st.markdown(rt.card(role, body), unsafe_allow_html=True)
    st.subheader("Search real jobs")
    role = st.selectbox("Role", list(ROLES))
    extra = st.text_input("Extra keywords (optional)", placeholder="e.g. fresher, remote")
    query = quote_plus(f"{role} {extra}".strip())
    st.link_button("Search on LinkedIn", f"https://www.linkedin.com/jobs/search/?keywords={query}")
    st.link_button("Search on Indeed", f"https://www.indeed.com/jobs?q={query}")
    st.link_button("Search on Naukri", f"https://www.naukri.com/{role.lower().replace(' ', '-')}-jobs")


def page_mock():
    st.header("🎤 Mock Interview")
    kind = st.selectbox("Interview type", ["HR", "Technical", "Behavioral"])
    topics = {"HR": ["HR"], "Behavioral": ["Behavioral"],
              "Technical": ["Python", "SQL", "Java", "DSA", "AI/ML"]}[kind]
    if kind == "Technical":
        topics = [st.selectbox("Topic", topics)]
    pool = [i for i, q in enumerate(QUESTIONS) if q[0] in topics]
    if st.button("🎲 New question") or st.session_state["mock_q"] not in pool:
        st.session_state["mock_q"] = random.choice(pool)
    index = st.session_state["mock_q"]
    topic, level, question, model, keywords = QUESTIONS[index]
    st.markdown(f"**{question}**  \n_{topic} · {level}_")
    answer = st.text_area("Your answer", key=f"ans_{index}", height=150)
    if st.button("✅ Submit answer"):
        if len(answer.split()) < 5:
            st.warning("Please write a longer answer first.")
        else:
            score, hit, miss = score_answer(answer, keywords)
            st.session_state["mock_scores"].append(score)
            log(f"Mock interview ({topic}): {score}/100")
            st.metric("Score", f"{score}/100")
            if hit:
                st.success("Good points covered: " + ", ".join(hit))
            if miss:
                st.warning("Try to mention: " + ", ".join(miss))
            if len(answer.split()) < 40:
                st.info("Add more detail. Aim for 40 words or more.")
            with st.expander("Model answer"):
                st.write(model)
    st.caption("Feedback is keyword-based (not AI). It checks key points and answer length.")


def page_questions():
    st.header("📚 Interview Questions")
    topic = st.selectbox("Topic", ["All"] + sorted({q[0] for q in QUESTIONS}))
    level = st.selectbox("Difficulty", ["All", "Easy", "Medium"])
    for t, lv, question, model, _ in QUESTIONS:
        if topic in ("All", t) and level in ("All", lv):
            with st.expander(f"[{t} · {lv}] {question}"):
                st.write(model)


def page_gap():
    st.header("🧭 Skill Gap Analyzer")
    roles = list(ROLES)
    role = st.selectbox("Target job role", roles,
                        index=roles.index(st.session_state["profile"]["role"]))
    have = my_skills()
    need = ROLES[role][0]
    existing = [s for s in need if s in have]
    missing = [s for s in need if s not in have]
    if not have:
        st.info("Analyze a resume or add skills in your profile for accurate results.")
    left, right = st.columns(2)
    left.markdown(rt.card("✅ Existing skills", rt.chips(existing, "chip-good", "None yet")), unsafe_allow_html=True)
    right.markdown(rt.card("⚠️ Missing skills", rt.chips(missing, "chip-miss", "Nothing missing!")), unsafe_allow_html=True)
    st.subheader("Learning priorities")
    learned = set(st.session_state["learned"])
    for number, skill in enumerate(missing, 1):
        st.markdown(f"**{number}. {rt.pretty(skill)}**: {rt.LEARNING_TIPS[rt.SKILL_CATEGORY[skill]]}")
        if st.checkbox("Mark as learned", key="learn_" + skill, value=skill in learned):
            learned.add(skill)
        else:
            learned.discard(skill)
    st.session_state["learned"] = sorted(learned)


def page_progress():
    st.header("📈 Progress Tracker")
    st.progress(overall_progress() / 100, text=f"Overall preparation: {overall_progress()}%")
    history = st.session_state["history"]
    scores = st.session_state["mock_scores"]
    st.subheader("Resume analyses")
    for number, item in enumerate(history, 1):
        st.write(f"{number}. Match {item['score']}% · {len(item['missing'])} skills missing")
    if not history:
        st.write("None yet.")
    st.subheader("Mock interview scores")
    if scores:
        st.metric("Average score", f"{round(sum(scores) / len(scores))}/100")
        if len(scores) > 1:
            st.line_chart(scores)
    else:
        st.write("None yet.")
    st.subheader("Skills learned")
    st.markdown(rt.chips(st.session_state["learned"], "chip-good", "None yet"), unsafe_allow_html=True)


def page_expiry():
    st.header("⏰ Expiry Detection")
    with st.form("doc_form", clear_on_submit=True):
        name = st.text_input("Document name", placeholder="e.g. Passport, Certificate")
        expiry = st.date_input("Expiry date", value=date.today())
        if st.form_submit_button("Add document"):
            if name.strip():
                st.session_state["docs"].append((name.strip(), expiry))
                log(f"Added document: {name.strip()}")
            else:
                st.warning("Please enter a document name.")
    for name, expiry in sorted(st.session_state["docs"], key=lambda d: d[1]):
        left = days_left(expiry)
        if left < 0:
            st.error(f"❌ {name}: expired {-left} days ago ({expiry})")
        elif left <= 30:
            st.warning(f"⚠️ {name}: expires in {left} days ({expiry})")
        else:
            st.success(f"✅ {name}: {left} days left ({expiry})")
    if not st.session_state["docs"]:
        st.info("No documents added yet.")


def page_profile():
    st.header("👤 Profile & Settings")
    profile = st.session_state["profile"]
    roles = list(ROLES)
    with st.form("profile_form"):
        name = st.text_input("Name", profile["name"])
        email = st.text_input("Email", profile["email"])
        interests = st.text_input("Career interests", profile["interests"])
        role = st.selectbox("Preferred job role", roles, index=roles.index(profile["role"]))
        skills = st.text_area("Your skills (separate with commas)", profile["skills"])
        if st.form_submit_button("Save profile"):
            if email and "@" not in email:
                st.error("Please enter a valid email address.")
            else:
                st.session_state["profile"] = {"name": name, "email": email, "interests": interests,
                                               "role": role, "skills": skills}
                st.success("Profile saved.")
    found = rt.find_skills(profile["skills"])
    if found:
        st.write("Skills recognised: " + ", ".join(rt.pretty(s) for s in sorted(found)))
    if st.button("Clear all my data"):
        for key in ["history", "activity", "mock_scores", "learned", "docs"]:
            st.session_state[key] = []
        st.success("Data cleared.")
    st.caption("Data is kept only while this browser session is open.")


def main():
    st.set_page_config(page_title="CareerPilot", page_icon="🎯", layout="wide")
    st.markdown(rt.CSS, unsafe_allow_html=True)
    init()
    st.title("🎯 CareerPilot")
    st.selectbox("Menu", PAGES, key="page")
    routes = {"Home": page_home, "Dashboard": page_dashboard,
              "Resume Analyzer & Job Match": page_resume, "Jobs": page_jobs,
              "Mock Interviews": page_mock, "Interview Questions": page_questions,
              "Skill Gap Analyzer": page_gap, "Progress Tracker": page_progress,
              "Expiry Detection": page_expiry, "Profile & Settings": page_profile}
    routes[st.session_state["page"]]()


if __name__ == "__main__":
    main()
