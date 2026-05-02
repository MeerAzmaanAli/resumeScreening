import re
import PyPDF2
from typing import List, Dict, Tuple

SKILLS_KEYWORDS = {
    "python": ["python", "py"],
    "javascript": ["javascript", "js", "node", "nodejs"],
    "java": ["java"],
    "csharp": ["c#", "csharp", ".net"],
    "react": ["react", "reactjs"],
    "fastapi": ["fastapi"],
    "django": ["django"],
    "sql": ["sql", "mysql", "postgresql", "postgres"],
    "mongodb": ["mongodb", "mongo"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "aws": ["aws", "amazon"],
    "gcp": ["gcp", "google cloud"],
    "git": ["git", "github", "gitlab"],
    "api": ["rest api", "api", "restful"],
    "machine learning": ["machine learning", "ml", "deep learning"],
    "data science": ["data science", "analytics"],
}

def extract_text_from_pdf(pdf_content: bytes) -> str:
    """Extract text from PDF bytes"""
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_content)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        raise ValueError(f"Error parsing PDF: {str(e)}")

def extract_skills(text: str) -> List[str]:
    """Extract skills from resume text"""
    text_lower = text.lower()
    found_skills = set()
    
    for skill_name, keywords in SKILLS_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text_lower:
                found_skills.add(skill_name)
                break
    
    return list(found_skills)

def extract_experience_years(text: str) -> int:
    """Extract approximate years of experience"""
    # Look for patterns like "5 years", "2+ years", etc.
    match = re.search(r'(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s*)?experience', text, re.IGNORECASE)
    if match:
        return int(match.group(1))
    return 0

def parse_resume(resume_text: str) -> Dict:
    """Parse resume and extract structured data"""
    return {
        "raw_text": resume_text,
        "skills": extract_skills(resume_text),
        "experience_years": extract_experience_years(resume_text)
    }

def extract_jd_skills(jd_text: str) -> List[str]:
    """Extract required skills from job description"""
    return extract_skills(jd_text)
