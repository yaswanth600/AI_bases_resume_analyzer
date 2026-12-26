"""Step 3-4: score resumes against jobs (TF-IDF + cosine similarity + skills + experience)."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Final score = weighted sum of three parts (weights add up to 1.0)
W_SKILLS, W_TEXT, W_EXP = 0.55, 0.30, 0.15


def text_similarity(resume_texts: list[str], target_texts: list[str]):
    """Matrix [len(resumes) x len(targets)] of TF-IDF cosine similarities."""
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    vec.fit(resume_texts + target_texts)
    return cosine_similarity(vec.transform(resume_texts), vec.transform(target_texts))


def combine(resume_skills, resume_exp, target_skills, target_min_exp, cosine):
    resume_skills, target_skills = set(resume_skills), set(target_skills)
    matched = sorted(resume_skills & target_skills)
    missing = sorted(target_skills - resume_skills)
    coverage = len(matched) / len(target_skills) if target_skills else 0.0
    exp_fit = 1.0 if target_min_exp <= 0 else min(1.0, resume_exp / target_min_exp)
    # cosine values are usually small (0.1-0.5), so stretch them for a readable score
    text_part = min(1.0, cosine * 2.5)
    score = W_SKILLS * coverage + W_TEXT * text_part + W_EXP * exp_fit
    return {"score": round(score * 100), "matched": matched, "missing": missing,
            "skill_pct": round(coverage * 100), "text_pct": round(text_part * 100), "exp_pct": round(exp_fit * 100)}


def recommend_jobs(resume: dict, jobs: list[dict], top_n: int = 5):
    """resume: {text, skills, experience}. jobs: dicts with title, skills(list), min_exp, doc."""
    sims = text_similarity([resume["text"]], [j["doc"] for j in jobs])[0]
    out = []
    for job, cos in zip(jobs, sims):
        r = combine(resume["skills"], resume["experience"], job["skills"], job["min_exp"], cos)
        out.append({**job, **r})
    return sorted(out, key=lambda x: x["score"], reverse=True)[:top_n]


def rank_candidates(resumes: list[dict], jd: dict):
    """resumes: dicts with text/skills/experience. jd: {text, skills, min_exp}."""
    sims = text_similarity([r["text"] for r in resumes], [jd["text"]])[:, 0]
    out = []
    for res, cos in zip(resumes, sims):
        r = combine(res["skills"], res["experience"], jd["skills"], jd["min_exp"], cos)
        out.append({**res, **r})
    return sorted(out, key=lambda x: x["score"], reverse=True)
