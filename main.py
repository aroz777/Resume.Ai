from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import os
import tempfile
import asyncio
from dotenv import load_dotenv

from services.resume_parser import ResumeParser
from services.ai_analyzer import AIAnalyzer
from services.ats_optimizer import ATSOptimizer
from services.cover_letter_generator import CoverLetterGenerator
from config import settings, validate_config

load_dotenv()

app = FastAPI(
    title="Resume Analyzer & Enhancer",
    description="AI-Powered Resume Analyzer that suggests improvements and generates cover letters",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
try:
    resume_parser = ResumeParser()
    ai_analyzer = AIAnalyzer()
    ats_optimizer = ATSOptimizer()
    cover_letter_generator = CoverLetterGenerator()
except Exception as e:
    print(f"ERROR: Error initializing services: {e}")
    raise e

@app.on_event("startup")
async def startup_event():
    """Validate configuration on startup"""
    try:
        validate_config()
        print("SUCCESS: Configuration validated successfully")
        print(f"Resume Analyzer API starting on port 8000")
    except ValueError as e:
        print(f"ERROR: Configuration error: {e}")
        raise e

# Data models
class AnalysisRequest(BaseModel):
    job_description: str
    resume_text: str

class CoverLetterRequest(BaseModel):
    job_description: str
    resume_text: str
    company_name: str
    position_title: str

class AnalysisResponse(BaseModel):
    resume_score: int
    ats_score: int
    keywords_found: List[str]
    missing_keywords: List[str]
    suggestions: List[str]
    formatting_issues: List[str]
    strengths: List[str]

@app.get("/")
async def root():
    return {"message": "Resume Analyzer & Enhancer API is running!"}

@app.post("/upload-resume")
async def upload_resume(file: UploadFile = File(...)):
    """Upload and parse a resume file (PDF, DOCX, or TXT)"""
    try:
        # Validate file type
        allowed_types = ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "text/plain"]
        if file.content_type not in allowed_types:
            raise HTTPException(status_code=400, detail="Unsupported file type. Please upload PDF, DOCX, or TXT files.")
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # Parse resume
            resume_text = await resume_parser.parse_file(tmp_file_path, file.content_type)
            
            return {
                "success": True,
                "filename": file.filename,
                "resume_text": resume_text,
                "word_count": len(resume_text.split())
            }
        finally:
            # Clean up temporary file
            os.unlink(tmp_file_path)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.post("/analyze-resume", response_model=AnalysisResponse)
async def analyze_resume(request: AnalysisRequest):
    """Analyze resume against job description using AI"""
    try:
        # Run analysis
        analysis_result = await ai_analyzer.analyze_resume(
            resume_text=request.resume_text,
            job_description=request.job_description
        )
        
        # Get ATS optimization
        ats_result = await ats_optimizer.optimize_for_ats(
            resume_text=request.resume_text,
            job_description=request.job_description
        )
        
        # Combine results
        response = AnalysisResponse(
            resume_score=analysis_result.get("resume_score", 0),
            ats_score=ats_result.get("ats_score", 0),
            keywords_found=analysis_result.get("keywords_found", []),
            missing_keywords=analysis_result.get("missing_keywords", []),
            suggestions=analysis_result.get("suggestions", []),
            formatting_issues=ats_result.get("formatting_issues", []),
            strengths=analysis_result.get("strengths", [])
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing resume: {str(e)}")

@app.post("/generate-cover-letter")
async def generate_cover_letter(request: CoverLetterRequest):
    """Generate a personalized cover letter based on resume and job description"""
    try:
        cover_letter = await cover_letter_generator.generate_cover_letter(
            resume_text=request.resume_text,
            job_description=request.job_description,
            company_name=request.company_name,
            position_title=request.position_title
        )
        
        return {
            "success": True,
            "cover_letter": cover_letter,
            "word_count": len(cover_letter.split())
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating cover letter: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Resume Analyzer & Enhancer"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 