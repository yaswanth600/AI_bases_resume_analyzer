"""Step 2: pull skills, experience, education and contact details from text."""
import re

# alias (lower case) -> canonical skill name
ALIASES = {
    "python": "Python", "java": "Java", "c++": "C++", "javascript": "JavaScript", "js": "JavaScript",
    "typescript": "TypeScript", "sql": "SQL", "mysql": "SQL", "postgresql": "SQL", "postgres": "SQL",
    "html": "HTML", "css": "CSS", "react": "React", "reactjs": "React", "react.js": "React",
    "node": "Node.js", "nodejs": "Node.js", "node.js": "Node.js", "express": "Express",
    "mongodb": "MongoDB", "flask": "Flask", "django": "Django", "fastapi": "FastAPI",
    "spring": "Spring", "spring boot": "Spring", "rest api": "REST API", "rest": "REST API",
    "git": "Git", "github": "Git", "docker": "Docker", "kubernetes": "Kubernetes", "aws": "AWS",
    "azure": "Azure", "linux": "Linux", "machine learning": "Machine Learning", "ml": "Machine Learning",
    "deep learning": "Deep Learning", "nlp": "NLP", "natural language processing": "NLP",
    "computer vision": "Computer Vision", "opencv": "OpenCV", "tensorflow": "TensorFlow",
    "pytorch": "PyTorch", "keras": "Keras", "scikit-learn": "Scikit-learn", "sklearn": "Scikit-learn",
    "pandas": "Pandas", "numpy": "NumPy", "matplotlib": "Matplotlib", "statistics": "Statistics",
    "data analysis": "Data Analysis", "data visualization": "Data Visualization",
    "power bi": "Power BI", "tableau": "Tableau", "excel": "Excel", "figma": "Figma",
    "ui/ux": "UI/UX", "ux": "UI/UX", "selenium": "Selenium", "testing": "Testing",
    "agile": "Agile", "jira": "Jira", "networking": "Networking", "cybersecurity": "Cybersecurity",
    "android": "Android", "kotlin": "Kotlin", "flutter": "Flutter",
}
_PATTERNS = sorted(ALIASES, key=len, reverse=True)
_REGEX = re.compile(r"(?<![A-Za-z0-9+#.])(" + "|".join(re.escape(a) for a in _PATTERNS) + r")(?![A-Za-z0-9+#])", re.I)

DEGREES = {
    "Ph.D": r"\bph\.?d\b|\bdoctorate\b",
    "M.Tech / M.E": r"\bm\.?\s?tech\b|\bm\.?e\b\.?(?=\s|,|$)|\bmaster of technology\b",
    "MCA": r"\bmca\b", "MBA": r"\bmba\b", "M.Sc": r"\bm\.?\s?sc\b",
    "B.Tech / B.E": r"\bb\.?\s?tech\b|\bb\.?e\b\.?(?=\s|,|$)|\bbachelor of (technology|engineering)\b",
    "BCA": r"\bbca\b", "B.Sc": r"\bb\.?\s?sc\b", "B.Com": r"\bb\.?\s?com\b", "Diploma": r"\bdiploma\b",
}


def extract_skills(text: str) -> list[str]:
    found = {ALIASES[m.group(1).lower()] for m in _REGEX.finditer(text)}
    return sorted(found)


def extract_experience(text: str) -> float:
    """Years of experience stated in the text; internships count as 0.5 if nothing else is stated."""
    years = [float(y) for y in re.findall(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)", text, re.I)]
    years = [y for y in years if y <= 40]
    if years:
        return max(years)
    return 0.5 if re.search(r"intern", text, re.I) else 0.0


def extract_education(text: str) -> list[str]:
    return [name for name, pat in DEGREES.items() if re.search(pat, text, re.I)]


def extract_contact(text: str) -> dict:
    email = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    phone = re.search(r"(?:\+?\d{1,3}[\s-]?)?\d{10}", text.replace(" ", ""))
    first_line = next((l.strip() for l in text.splitlines() if l.strip()), "Unknown")
    return {"name": first_line[:60], "email": email.group(0) if email else "", "phone": phone.group(0) if phone else ""}
