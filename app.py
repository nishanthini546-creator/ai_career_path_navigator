import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3
import json
from datetime import datetime

st.set_page_config(page_title="AI Career Guidance Demo", page_icon="🎓", layout="centered")

st.title("🎓 AI-Based Career Guidance — Demo Prototype")
st.write("This is a beginner-friendly prototype showing input → analysis → roadmap. It’s rule-based, no external APIs.")

# ---------- Database ----------
def get_db_conn():
    conn = sqlite3.connect("students.db", check_same_thread=False)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS submissions(
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               name TEXT, education TEXT, interests TEXT, skills TEXT,
               timestamp TEXT
           )"""
    )
    return conn

CAREERS = {
    "Data Scientist": {
        "required": ["python", "sql", "statistics", "ml", "pandas"],
        "roadmap": ["Learn Python + Pandas", "Master SQL & statistics", "Study ML basics", "Build 2–3 mini projects", "Create GitHub portfolio"]
    },
    "Web Developer": {
        "required": ["html", "css", "javascript", "react"],
        "roadmap": ["HTML/CSS basics", "JavaScript + DOM", "React basics + small app", "Deploy site on Netlify/Vercel"]
    },
    "Data Analyst": {
        "required": ["sql", "excel", "python", "visualization"],
        "roadmap": ["Learn SQL + Excel", "Practice data visualization", "Do dashboard project", "Publish on GitHub/LinkedIn"]
    }
}

def score_careers(user_skills):
    skills = {s.strip().lower() for s in user_skills.split(",") if s.strip()}
    scores = {}
    for career, info in CAREERS.items():
        req = set(info["required"])
        scores[career] = len(req.intersection(skills)) / len(req)
    return dict(sorted(scores.items(), key=lambda x: x[1], reverse=True)), skills

def plot_skill_gaps(required, user_skills):
    fig, ax = plt.subplots()
    vals = [1 if s in user_skills else 0 for s in required]
    ax.bar(required, vals)
    ax.set_ylim(0,1)
    ax.set_ylabel("Have (1) / Need (0)")
    ax.set_title("Skill Gap Analysis")
    plt.xticks(rotation=25)
    return fig

# ---------- Form ----------
st.header("Step 1 — Enter your details")
with st.form("student_form"):
    name = st.text_input("Name", "Student")
    education = st.selectbox("Education Level", ["Diploma", "Undergraduate", "Postgraduate"])
    interests = st.text_input("Interests (comma separated)", "Data Science, Web Development")
    skills = st.text_area("Skills (comma separated)", "Python, SQL, HTML")
    submitted = st.form_submit_button("Analyze")

if submitted:
    conn = get_db_conn()
    conn.execute(
        "INSERT INTO submissions(name, education, interests, skills, timestamp) VALUES (?, ?, ?, ?, ?)",
        (name, education, interests, skills, datetime.now().isoformat())
    )
    conn.commit()

    scores, skillset = score_careers(skills)
    top = list(scores.items())[:2]

    st.header("Step 2 — Recommendations")
    for career, sc in top:
        st.write(f"👉 {career} — match score {sc*100:.1f}%")

    if top:
        best_career = top[0][0]
        st.header("Step 3 — Roadmap & Skill Gaps")
        req = CAREERS[best_career]["required"]
        st.pyplot(plot_skill_gaps(req, skillset))
        st.subheader(f"Roadmap for {best_career}")
        for step in CAREERS[best_career]["roadmap"]:
            st.write("-", step)

        result = {
            "name": name,
            "education": education,
            "skills": list(skillset),
            "recommendations": [c for c,_ in top],
            "roadmap": CAREERS[best_career]["roadmap"]
        }
        st.download_button("Download Plan (JSON)", json.dumps(result, indent=2), file_name="career_plan.json")
