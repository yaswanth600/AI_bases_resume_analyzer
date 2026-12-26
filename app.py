"""AI-Based Resume Analyzer and Job Recommendation System  (Flask web app)."""
import pandas as pd
from flask import Flask, render_template, request

from analyzer.matcher import rank_candidates, recommend_jobs
from analyzer.parser import extract_text
from analyzer.skills import (extract_contact, extract_education, extract_experience, extract_skills)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB upload limit


def load_jobs(path="data/jobs.csv"):
    df = pd.read_csv(path).fillna("")
    jobs = []
    for r in df.to_dict("records"):
        skills = [s.strip() for s in str(r["skills"]).split(";") if s.strip()]
        jobs.append({**r, "skills": skills, "min_exp": float(r["min_exp"]),
                     "doc": f'{r["title"]} {" ".join(skills)} {r["description"]}'})
    return jobs


JOBS = load_jobs()


def analyse(filename: str, data: bytes) -> dict:
    text = extract_text(filename, data)
    return {"file": filename, "text": text, "skills": extract_skills(text),
            "experience": extract_experience(text), "education": extract_education(text),
            **extract_contact(text)}


@app.route("/", methods=["GET", "POST"])
def candidate():
    """Candidate page: upload one resume -> analysis + job recommendations."""
    ctx = {"resume": None, "jobs": None, "error": None}
    if request.method == "POST":
        f = request.files.get("resume")
        if not f or not f.filename:
            ctx["error"] = "Please choose a resume file."
        else:
            try:
                resume = analyse(f.filename, f.read())
                ctx.update(resume=resume, jobs=recommend_jobs(resume, JOBS, top_n=5))
            except Exception as e:  # show friendly message instead of crashing
                ctx["error"] = str(e)
    return render_template("candidate.html", **ctx)


@app.route("/recruiter", methods=["GET", "POST"])
def recruiter():
    """Recruiter page: paste a job description + upload resumes -> ranked candidates."""
    ctx = {"ranked": None, "jd": None, "errors": [], "form_jd": ""}
    if request.method == "POST":
        jd_text = request.form.get("jd", "").strip()
        ctx["form_jd"] = jd_text
        files = [f for f in request.files.getlist("resumes") if f.filename]
        if not jd_text or not files:
            ctx["errors"].append("Paste a job description and upload at least one resume.")
        else:
            jd = {"text": jd_text, "skills": extract_skills(jd_text), "min_exp": extract_experience(jd_text)}
            if not jd["skills"]:
                ctx["errors"].append("No known skills found in the job description. Mention skills such as Python, SQL, React.")
            else:
                resumes = []
                for f in files:
                    try:
                        resumes.append(analyse(f.filename, f.read()))
                    except Exception as e:
                        ctx["errors"].append(f"{f.filename}: {e}")
                if resumes:
                    ctx.update(ranked=rank_candidates(resumes, jd), jd=jd)
    return render_template("recruiter.html", **ctx)


if __name__ == "__main__":
    app.run(debug=True)
