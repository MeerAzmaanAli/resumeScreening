from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Dict, Tuple
from utils.parser import extract_skills

# Load model once
model = SentenceTransformer('all-MiniLM-L6-v2')

def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Calculate cosine similarity between two vectors"""
    norm_a = a / np.linalg.norm(a)
    norm_b = b / np.linalg.norm(b)
    return float(np.dot(norm_a, norm_b))

def calculate_match_score(jd_text: str, resume_text: str) -> Tuple[int, List[str], List[str]]:
    """
    Calculate match score between JD and resume using embeddings
    Returns: (score, matched_skills, missing_skills)
    """
    # Get embeddings
    jd_embedding = model.encode(jd_text, convert_to_numpy=True)
    resume_embedding = model.encode(resume_text, convert_to_numpy=True)
    
    # Calculate semantic similarity (0-1 range)
    semantic_score = cosine_similarity(jd_embedding, resume_embedding)
    
    # Extract skills
    jd_skills = set(extract_skills(jd_text))
    resume_skills = set(extract_skills(resume_text))
    
    # Calculate skill match ratio
    if jd_skills:
        matched_skills = list(jd_skills & resume_skills)
        missing_skills = list(jd_skills - resume_skills)
        skill_match_ratio = len(matched_skills) / len(jd_skills)
    else:
        matched_skills = list(resume_skills)
        missing_skills = []
        skill_match_ratio = 0.5
    
    # Combined score: 70% semantic similarity + 30% skill match
    final_score = int((semantic_score * 0.7 + skill_match_ratio * 0.3) * 100)
    final_score = min(100, max(0, final_score))
    
    return final_score, matched_skills, missing_skills

def generate_explanation(score: int, matched_skills: List[str], missing_skills: List[str]) -> str:
    """Generate brief explanation of match"""
    if score >= 80:
        return f"Excellent match. Has {len(matched_skills)} required skills. Missing: {', '.join(missing_skills) if missing_skills else 'none'}."
    elif score >= 60:
        return f"Good match with {len(matched_skills)} relevant skills. Consider for interview. Missing: {', '.join(missing_skills[:2])}."
    elif score >= 40:
        return f"Moderate match. Only {len(matched_skills)} of required skills present. Needs development in: {', '.join(missing_skills[:2])}."
    else:
        return f"Low match. Missing key skills: {', '.join(missing_skills[:3])}. Consider for training pipeline."
