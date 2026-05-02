from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List
import io
from pathlib import Path

from utils.parser import parse_resume, extract_text_from_pdf
from utils.matcher import calculate_match_score, generate_explanation

app = FastAPI(
    title="Smart Resume Screening API",
    description="AI-powered resume screening using embeddings",
    version="1.0.0"
)

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_FILE = BASE_DIR / "frontend" / "index.html"

class ScreeningResult(BaseModel):
    resume_name: str
    match_score: int
    matched_skills: List[str]
    missing_skills: List[str]
    explanation: str

class ScreeningResponse(BaseModel):
    job_description: str
    results: List[ScreeningResult]
    total_resumes: int


@app.get("/", response_class=HTMLResponse)
def frontend() -> str:
    """Serve the basic screening UI."""
    if FRONTEND_FILE.exists():
        return FRONTEND_FILE.read_text(encoding="utf-8")
    return "<h1>Smart Resume Screening API</h1><p>Frontend file not found.</p>"

@app.post("/screen-resumes", response_model=ScreeningResponse)
async def screen_resumes(
    job_description: str = Form(...),
    resumes: List[UploadFile] = File(...)
):
    """
    Screen multiple resumes against a job description
    
    Accepts:
    - job_description: Text of the job description
    - resumes: PDF or text files (.pdf, .txt)
    
    Returns:
    - Match scores with skill analysis for each resume
    """
    
    results = []
    
    for resume_file in resumes:
        try:
            # Read resume content
            content = await resume_file.read()
            
            # Extract text based on file type
            if resume_file.filename.endswith('.pdf'):
                resume_text = extract_text_from_pdf(io.BytesIO(content))
            else:
                resume_text = content.decode('utf-8')
            
            # Calculate match
            score, matched_skills, missing_skills = calculate_match_score(
                job_description, 
                resume_text
            )
            
            # Generate explanation
            explanation = generate_explanation(score, matched_skills, missing_skills)
            
            # Add result
            results.append(ScreeningResult(
                resume_name=resume_file.filename,
                match_score=score,
                matched_skills=matched_skills,
                missing_skills=missing_skills,
                explanation=explanation
            ))
        
        except Exception as e:
            results.append(ScreeningResult(
                resume_name=resume_file.filename,
                match_score=0,
                matched_skills=[],
                missing_skills=[],
                explanation=f"Error processing resume: {str(e)}"
            ))
    
    return ScreeningResponse(
        job_description=job_description[:100] + "..." if len(job_description) > 100 else job_description,
        results=results,
        total_resumes=len(results)
    )

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Resume Screening API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
