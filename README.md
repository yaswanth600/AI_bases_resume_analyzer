# AI-Based Resume Analyzer and Job Recommendation System

A Flask web app. **Candidates** upload a resume and get detected skills plus ranked job recommendations with skill gaps.
**Recruiters** paste a job description, upload many resumes, and get them ranked by match score.

## How to run

1. Install **Python 3.9 or newer** (tick "Add Python to PATH" on Windows). Check with `python --version`.
2. Open this folder in VS Code and open the terminal (Ctrl + `).
3. Create and activate a virtual environment:
   - Windows: `python -m venv venv` then `venv\Scripts\activate`
   - Mac/Linux: `python3 -m venv venv` then `source venv/bin/activate`
4. Install the libraries: `pip install -r requirements.txt`
5. Start the app: `python app.py`
6. Open **http://127.0.0.1:5000** in your browser.

Try it with the files in `samples/`:
- Candidate page (`/`): upload `samples/resume_priya.txt`.
- Recruiter page (`/recruiter`): paste `samples/job_description.txt`, select all three sample resumes.

Run the automated tests: `python -m unittest discover -s tests`

## Project structure

```
app.py                 Flask routes (candidate + recruiter pages)
analyzer/parser.py     Reads text from PDF / DOCX / TXT
analyzer/skills.py     Skill dictionary, experience, education, contact extraction
analyzer/matcher.py    TF-IDF + cosine similarity and final scoring
data/jobs.csv          Job database (edit or add rows)
templates/, static/    HTML pages and CSS
samples/, tests/       Sample inputs and unit tests
```

## How it works

1. **Parse**: text is extracted from the uploaded file (pdfplumber, python-docx).
2. **Extract**: a skill dictionary with aliases (JS -> JavaScript, ML -> Machine Learning) finds skills; regex finds years of experience and degrees.
3. **Vectorize**: resume and job text are converted to TF-IDF vectors (scikit-learn).
4. **Score**: `Score = 0.55 x skill coverage + 0.30 x text similarity (cosine) + 0.15 x experience fit`. The weights are at the top of `analyzer/matcher.py`.
5. **Explain**: every result lists matched skills, missing skills and the three sub-scores.

## Customising

- Add jobs: append a row to `data/jobs.csv` (skills separated by `;`).
- Add skills: add entries to `ALIASES` in `analyzer/skills.py`.
- Change weights: edit `W_SKILLS`, `W_TEXT`, `W_EXP` in `analyzer/matcher.py`.

## Troubleshooting

- `python` not found: use `py` (Windows) or `python3` (Mac/Linux).
- `No module named flask`: the virtual environment is not active, or step 4 was skipped.
- "No readable text found": the PDF is a scanned image. Use a text-based PDF (OCR is a future enhancement).
- Port 5000 busy: change the last line of `app.py` to `app.run(debug=True, port=5001)`.

## Limitations

Only skills in the dictionary are detected, experience is read from phrases like "3 years", and scores support human decisions rather than replace them.
