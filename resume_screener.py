import re
import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# job profiles - basically what skills we expect for each role
JOB_PROFILES = {
    "Data Scientist": {
        "skills": ["python", "machine learning", "deep learning", "tensorflow", "pytorch",
                   "pandas", "numpy", "statistics", "sql", "data analysis", "scikit-learn",
                   "matplotlib", "seaborn", "nlp", "computer vision"],
        "experience_keywords": ["model", "trained", "deployed", "accuracy", "dataset", "research"]
    },
    "Web Developer": {
        "skills": ["html", "css", "javascript", "react", "nodejs", "sql", "mongodb",
                   "git", "api", "rest", "typescript", "bootstrap", "php", "mysql"],
        "experience_keywords": ["website", "frontend", "backend", "deployed", "ui", "responsive"]
    },
    "DevOps Engineer": {
        "skills": ["docker", "kubernetes", "aws", "linux", "ci/cd", "jenkins", "terraform",
                   "ansible", "git", "bash", "python", "monitoring", "nginx", "azure"],
        "experience_keywords": ["pipeline", "deployment", "infrastructure", "automation", "cloud"]
    },
    "Android Developer": {
        "skills": ["java", "kotlin", "android", "firebase", "xml", "sqlite", "retrofit",
                   "mvvm", "git", "api", "room", "jetpack", "material design"],
        "experience_keywords": ["app", "playstore", "published", "mobile", "ui", "activity"]
    },
    "Data Analyst": {
        "skills": ["excel", "sql", "python", "tableau", "power bi", "statistics",
                   "pandas", "data visualization", "r", "reporting", "pivot"],
        "experience_keywords": ["dashboard", "report", "insights", "trends", "kpi", "metrics"]
    }
}


def clean_text(text):
    # lowercase and remove extra spaces/special chars
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def extract_email(text):
    pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    match = re.search(pattern, text)
    return match.group() if match else "Not found"


def extract_phone(text):
    pattern = r'(\+91|0)?[-\s]?[6-9]\d{9}'
    match = re.search(pattern, text)
    return match.group() if match else "Not found"


def extract_name(text):
    # very basic - just takes first line as name
    lines = text.strip().split('\n')
    for line in lines:
        line = line.strip()
        if len(line.split()) <= 4 and len(line) > 2:
            return line
    return "Unknown"


def count_experience_years(text):
    # look for patterns like "2 years", "3+ years" etc
    pattern = r'(\d+)\+?\s*years?\s*(of)?\s*(experience|exp)?'
    matches = re.findall(pattern, text.lower())
    if matches:
        return max([int(m[0]) for m in matches])
    return 0


def get_skill_match(resume_text, job_name):
    skills = JOB_PROFILES[job_name]["skills"]
    found = []
    missing = []
    for skill in skills:
        if skill in resume_text.lower():
            found.append(skill)
        else:
            missing.append(skill)
    
    score = round((len(found) / len(skills)) * 100, 2)
    return score, found, missing


def classify_resume(resume_text):
    cleaned = clean_text(resume_text)
    
    results = []
    for job in JOB_PROFILES:
        skill_score, found_skills, missing_skills = get_skill_match(resume_text, job)
        
        # also check experience keywords
        exp_kw = JOB_PROFILES[job]["experience_keywords"]
        exp_count = sum(1 for kw in exp_kw if kw in cleaned)
        exp_bonus = (exp_count / len(exp_kw)) * 20  # max 20 bonus points
        
        total_score = min(skill_score + exp_bonus, 100)
        
        results.append({
            "job": job,
            "score": round(total_score, 2),
            "matched_skills": found_skills,
            "missing_skills": missing_skills[:5]  # show top 5 missing only
        })
    
    # sort by score descending
    results.sort(key=lambda x: x["score"], reverse=True)
    return results


def rank_resumes(resume_list, target_job):
    """Ranks multiple resumes for a specific job role"""
    ranked = []
    for i, resume in enumerate(resume_list):
        results = classify_resume(resume["text"])
        for r in results:
            if r["job"] == target_job:
                ranked.append({
                    "candidate": resume.get("name", f"Candidate {i+1}"),
                    "score": r["score"],
                    "matched_skills": r["matched_skills"]
                })
                break
    
    ranked.sort(key=lambda x: x["score"], reverse=True)
    return ranked


def screen_resume(resume_text):
    print("\n" + "="*60)
    print("         RESUME SCREENING SYSTEM")
    print("="*60)
    
    name = extract_name(resume_text)
    email = extract_email(resume_text)
    phone = extract_phone(resume_text)
    exp_years = count_experience_years(resume_text)
    
    print(f"\n[Candidate Info]")
    print(f"  Name    : {name}")
    print(f"  Email   : {email}")
    print(f"  Phone   : {phone}")
    print(f"  Experience: ~{exp_years} years")
    
    print(f"\n[Job Fit Analysis]")
    results = classify_resume(resume_text)
    
    best_fit = results[0]
    print(f"\n  Best Match --> {best_fit['job']} ({best_fit['score']}%)")
    print(f"\n  Top 3 Job Matches:")
    for i, r in enumerate(results[:3]):
        bar = "#" * int(r['score'] / 5)
        print(f"  {i+1}. {r['job']:<20} {r['score']:>6}%  [{bar:<20}]")
    
    print(f"\n  Skills Found ({len(best_fit['matched_skills'])}):")
    print("  ", ", ".join(best_fit['matched_skills']) if best_fit['matched_skills'] else "None")
    
    print(f"\n  Skills Missing (top 5):")
    print("  ", ", ".join(best_fit['missing_skills']) if best_fit['missing_skills'] else "All matched!")
    
    # simple decision
    if best_fit['score'] >= 70:
        status = "SHORTLISTED"
    elif best_fit['score'] >= 45:
        status = "REVIEW"
    else:
        status = "REJECTED"
    
    print(f"\n  Final Status: [{status}]")
    print("="*60)
    
    return results


# ---- sample resumes to test ----
sample_resumes = [
    """
    Arjun Mehta
    arjun.mehta@gmail.com  |  9876543210

    Objective: Seeking a Data Science role where I can apply my ML skills.

    Skills: Python, Machine Learning, Deep Learning, TensorFlow, Pandas, NumPy,
            Scikit-learn, SQL, Matplotlib, Statistics, NLP

    Experience:
    ML Intern - XYZ Tech (2022-2023) - 1 year
    - Built and trained classification models with 92% accuracy
    - Worked on NLP project for sentiment analysis on customer dataset
    - Deployed model using Flask API

    Education:
    B.Tech Computer Science - Delhi University (2023)
    """,
    
    """
    Priya Singh
    priya.singh@yahoo.com  |  8765432109

    Profile: Full Stack Web Developer with 2 years experience

    Technical Skills:
    HTML, CSS, JavaScript, React, NodeJS, MongoDB, MySQL, Git, REST API,
    Bootstrap, TypeScript

    Projects:
    - Built responsive e-commerce website using React and Node
    - Deployed on AWS, integrated payment gateway
    - Created REST API backend with authentication

    Education: BCA - Pune University 2022
    """,
    
    """
    Rahul Verma
    rahulv@outlook.com  |  7654321098

    Summary: Fresher looking for Android Developer position

    Skills: Java, Kotlin, Android Studio, XML, Firebase, SQLite, Git

    Projects:
    - Made a shopping app published on PlayStore
    - Implemented MVVM architecture with Room database
    - Used Retrofit for API calls
    
    Education: B.Tech - 2024
    """
]


if __name__ == "__main__":
    print("\nScreening individual resumes...\n")
    for resume_text in sample_resumes:
        screen_resume(resume_text)
        print()
    
    # also rank resumes for a specific job
    print("\n" + "="*60)
    print("  RANKING ALL RESUMES FOR: Data Scientist")
    print("="*60)
    
    resume_data = [
        {"name": "Arjun Mehta", "text": sample_resumes[0]},
        {"name": "Priya Singh", "text": sample_resumes[1]},
        {"name": "Rahul Verma", "text": sample_resumes[2]},
    ]
    
    ranked = rank_resumes(resume_data, "Data Scientist")
    print("\n  Rank | Candidate         | Score")
    print("  " + "-"*40)
    for i, r in enumerate(ranked):
        print(f"  {i+1:<5}| {r['candidate']:<18}| {r['score']}%")
    print()
