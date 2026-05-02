# Smart Resume Screening System (AI-Powered)

An intelligent resume screening API that matches resumes against job descriptions using embeddings-based semantic matching combined with skill extraction.

## Features

- **Dual Format Support**: Process PDF and plain text resumes
- **Semantic Matching**: Uses sentence transformers for intelligent job-resume matching
- **Skill Extraction**: Automatic detection of technical skills from both JD and resumes
- **Score Explanation**: Human-readable explanation for each match score
- **Fast Processing**: In-memory embeddings with lightweight model

## Tech Stack

- **FastAPI** - REST API framework
- **Sentence-Transformers** - Embeddings for semantic similarity
- **PyPDF2** - PDF parsing
- **NumPy** - Vector operations

## Setup

### 1. Clone & Navigate
```bash
git clone <repo-url>
cd smart-resume-screening
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

This downloads the embedding model (~130MB) on first run.

### 3. Run Server
```bash
python main.py
```

Server starts at `http://localhost:8000`

## API Usage

### Endpoint: `POST /screen-resumes`

**Request:**
```bash
curl -X POST "http://localhost:8000/screen-resumes" \
  -F "job_description=@job_description.txt" \
  -F "resumes=@resume1.pdf" \
  -F "resumes=@resume2.txt"
```

Or using Python:
```python
import requests

files = [
    ('resumes', open('resume1.pdf', 'rb')),
    ('resumes', open('resume2.txt', 'rb'))
]
data = {'job_description': open('jd.txt').read()}

response = requests.post(
    'http://localhost:8000/screen-resumes',
    files=files,
    data=data
)
print(response.json())
```

**Response:**
```json
{
  "job_description": "Senior Python Developer...",
  "results": [
    {
      "resume_name": "john_doe.pdf",
      "match_score": 82,
      "matched_skills": ["python", "fastapi", "sql", "docker"],
      "missing_skills": ["kubernetes", "aws"],
      "explanation": "Excellent match. Has 4 required skills. Missing: kubernetes, aws."
    },
    {
      "resume_name": "jane_smith.txt",
      "match_score": 45,
      "matched_skills": ["python", "sql"],
      "missing_skills": ["fastapi", "docker", "kubernetes"],
      "explanation": "Moderate match. Only 2 of required skills present..."
    }
  ],
  "total_resumes": 2
}
```

## Approach Explanation

### 1. Resume Parsing
- **PDF**: Extracted using PyPDF2
- **Text**: Direct string reading
- **Skills**: Regex + keyword matching against 16 common tech skills
- **Experience**: Pattern matching for years mentioned

### 2. Matching Algorithm
Hybrid approach combining:

**Semantic Similarity (70% weight)**
- Both JD and resume converted to embeddings using `all-MiniLM-L6-v2`
- Cosine similarity calculated (0-1 range)
- Captures contextual relevance beyond exact keywords

**Skill Match Ratio (30% weight)**
- Intersection of skills required vs. found
- Provides explicit skill matching transparency

**Final Score**: `(semantic_score × 0.7 + skill_ratio × 0.3) × 100`

### 3. Why Embeddings?
- Captures semantic meaning ("experienced with REST APIs" matches "API development")
- Handles synonyms and context
- More robust than TF-IDF for short text
- Lightweight model suitable for batch processing

## File Structure

```
smart-resume-screening/
├── main.py                 # FastAPI application
├── requirements.txt        # Dependencies
├── utils/
│   ├── __init__.py
│   ├── parser.py          # Resume/JD parsing
│   └── matcher.py         # Embeddings + matching logic
├── examples/
│   ├── jd_sample.txt
│   ├── resume1.txt
│   └── resume2.txt
└── README.md
```

## Testing

Use the included sample files:

```bash
curl -X POST "http://localhost:8000/screen-resumes" \
  -F "job_description=@examples/jd_sample.txt" \
  -F "resumes=@examples/resume1.txt" \
  -F "resumes=@examples/resume2.txt"
```

## Health Check

```bash
curl http://localhost:8000/health
```

## Performance Notes

- First request takes ~2-3s (model loading)
- Subsequent requests: ~500ms for 5 resumes
- Model size: ~130MB in-memory
- No external API calls required

## Future Enhancements

- [ ] Database persistence (SQLite/PostgreSQL)
- [ ] Resume ranking and bulk scoring
- [ ] Custom skill ontology
- [ ] Integration with ATS platforms
- [ ] Support for multiple languages
- [ ] Fine-tuned embeddings for specific domains

## License

MIT
