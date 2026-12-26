"""Run with:  python -m unittest discover -s tests"""
import io, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analyzer.skills import extract_skills, extract_experience
from app import app


class Tests(unittest.TestCase):
    def test_skill_aliases(self):
        self.assertEqual(extract_skills("I know JS, ML and node"), ["JavaScript", "Machine Learning", "Node.js"])

    def test_experience(self):
        self.assertEqual(extract_experience("3 years of experience"), 3.0)
        self.assertEqual(extract_experience("summer internship"), 0.5)

    def test_candidate_flow(self):
        c = app.test_client()
        data = {"resume": (io.BytesIO(b"Asha\nPython, SQL, pandas, Power BI, Excel. 2 years experience"), "r.txt")}
        r = c.post("/", data=data, content_type="multipart/form-data")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Data Analyst", r.data)

    def test_recruiter_flow(self):
        c = app.test_client()
        data = {"jd": "Need Python, SQL, Excel. 1 year experience.",
                "resumes": [(io.BytesIO(b"A\nPython SQL Excel 2 years"), "a.txt"), (io.BytesIO(b"B\nHTML CSS"), "b.txt")]}
        r = c.post("/recruiter", data=data, content_type="multipart/form-data")
        self.assertEqual(r.status_code, 200)
        self.assertLess(r.data.find(b"a.txt"), r.data.find(b"b.txt"))  # A ranked first


if __name__ == "__main__":
    unittest.main()
