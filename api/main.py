"""
FastAPI Application for Job Skill Extraction

Run with: uvicorn api.main:app --reload
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from src.extractors.rule_based import RuleBasedExtractor, ExtractionResult
from src.extractors.ml_based import MLBasedExtractor
from src.gap_analyzer import SkillGapAnalyzer, SkillGapResult

# Initialize FastAPI app
app = FastAPI(
    title="Job Skill Extractor API",
    description="Extract skills from job postings using NLP",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_path = Path(__file__).parent.parent / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

# Initialize extractors (lazy loading)
_rule_extractor = None
_ml_extractor = None


def get_extractor(method: str = "rule"):
    """Get or create the extractor instance."""
    global _rule_extractor, _ml_extractor
    if method == "ml":
        if _ml_extractor is None:
            _ml_extractor = MLBasedExtractor()
        return _ml_extractor
    else:
        if _rule_extractor is None:
            _rule_extractor = RuleBasedExtractor()
        return _rule_extractor


# Request/Response Models
class JobPostingRequest(BaseModel):
    """Request model for single job posting."""
    description: str
    title: Optional[str] = None
    method: Optional[str] = "rule"  # "rule" or "ml"


class BatchJobPostingRequest(BaseModel):
    """Request model for batch job postings."""
    postings: List[JobPostingRequest]
    method: Optional[str] = "rule"  # "rule" or "ml"


class SkillExtractionResponse(BaseModel):
    """Response model for skill extraction."""
    hard_skills: List[str]
    soft_skills: List[str]
    experience: List[str]
    education: List[str]
    title: Optional[str] = None


class BatchExtractionResponse(BaseModel):
    """Response model for batch extraction."""
    results: List[SkillExtractionResponse]
    total_processed: int


class SkillGapRequest(BaseModel):
    """Request model for skill gap analysis."""
    resume_description: str
    job_description: str
    method: Optional[str] = "rule"  # "rule" or "ml"


class SkillGapResponse(BaseModel):
    """Response model for skill gap analysis."""
    job_skills: SkillExtractionResponse
    resume_skills: SkillExtractionResponse
    matched_hard_skills: List[str]
    matched_soft_skills: List[str]
    missing_hard_skills: List[str]
    missing_soft_skills: List[str]
    match_percentage: float
    hard_skill_coverage: float
    soft_skill_coverage: float


# API Endpoints
@app.get("/")
async def root():
    """Serve the frontend."""
    index_path = Path(__file__).parent.parent / "static" / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {
        "message": "Job Skill Extractor API",
        "version": "1.0.0",
        "endpoints": {
            "extract": "/extract - Extract skills from a single job posting",
            "extract_batch": "/extract/batch - Extract skills from multiple postings",
            "health": "/health - Health check",
            "docs": "/docs - API documentation"
        }
    }


@app.get("/api")
async def api_info():
    """API information endpoint."""
    return {
        "message": "Job Skill Extractor API",
        "version": "1.0.0",
        "endpoints": {
            "extract": "/extract - Extract skills from a single job posting",
            "extract_batch": "/extract/batch - Extract skills from multiple postings",
            "health": "/health - Health check",
            "docs": "/docs - API documentation"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/extract", response_model=SkillExtractionResponse)
async def extract_skills(request: JobPostingRequest):
    """
    Extract skills from a single job posting.

    Args:
        request: Job posting with description, optional title, and method (rule/ml)

    Returns:
        Extracted skills and requirements
    """
    try:
        extractor = get_extractor(request.method or "rule")
        result = extractor.extract(request.description)

        return SkillExtractionResponse(
            hard_skills=result.hard_skills,
            soft_skills=result.soft_skills,
            experience=result.experience,
            education=result.education,
            title=request.title
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/extract/batch", response_model=BatchExtractionResponse)
async def extract_skills_batch(request: BatchJobPostingRequest):
    """
    Extract skills from multiple job postings.

    Args:
        request: List of job postings with method (rule/ml)

    Returns:
        List of extracted skills for each posting
    """
    try:
        extractor = get_extractor(request.method or "rule")
        results = []

        for posting in request.postings:
            result = extractor.extract(posting.description)
            results.append(SkillExtractionResponse(
                hard_skills=result.hard_skills,
                soft_skills=result.soft_skills,
                experience=result.experience,
                education=result.education,
                title=posting.title
            ))

        return BatchExtractionResponse(
            results=results,
            total_processed=len(results)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze-gap", response_model=SkillGapResponse)
async def analyze_skill_gap(request: SkillGapRequest):
    """
    Analyze skill gap between a resume and job posting.

    Args:
        request: Resume and job description with method (rule/ml)

    Returns:
        Skill gap analysis with matched and missing skills
    """
    try:
        analyzer = SkillGapAnalyzer(method=request.method or "rule")
        result = analyzer.analyze(request.resume_description, request.job_description)

        return SkillGapResponse(
            job_skills=SkillExtractionResponse(
                hard_skills=result.job_skills.hard_skills,
                soft_skills=result.job_skills.soft_skills,
                experience=result.job_skills.experience,
                education=result.job_skills.education
            ),
            resume_skills=SkillExtractionResponse(
                hard_skills=result.resume_skills.hard_skills,
                soft_skills=result.resume_skills.soft_skills,
                experience=result.resume_skills.experience,
                education=result.resume_skills.education
            ),
            matched_hard_skills=result.matched_hard_skills,
            matched_soft_skills=result.matched_soft_skills,
            missing_hard_skills=result.missing_hard_skills,
            missing_soft_skills=result.missing_soft_skills,
            match_percentage=result.match_percentage,
            hard_skill_coverage=result.hard_skill_coverage,
            soft_skill_coverage=result.soft_skill_coverage
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
