"""
TraceLens API Service Layer
FastAPI application for code analysis endpoint
"""

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(
    title="TraceLens API",
    description="AI-powered code analysis agent that maps features to implementation locations",
    version="1.0.0"
)


class ImplementationLocation(BaseModel):
    """Represents a single implementation location"""
    file: str
    function: Optional[str] = None
    lines: str


class FeatureAnalysis(BaseModel):
    """Represents a feature and its implementation locations"""
    feature_description: str
    implementation_location: List[ImplementationLocation]


class AnalysisResponse(BaseModel):
    """Response model for code analysis"""
    feature_analysis: List[FeatureAnalysis]
    execution_plan_suggestion: str


@app.get("/")
async def root():
    """Root endpoint - health check"""
    return {
        "message": "TraceLens API is running",
        "version": "1.0.0",
        "endpoints": {
            "analyze": "/analyze (POST) - Analyze code and map features to implementations"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_code(
    problem_description: str = Form(..., description="Natural language description of project requirements"),
    code_zip: UploadFile = File(..., description="ZIP archive containing complete source code")
):
    """
    Analyze code and map features to implementation locations.
    
    Accepts:
    - problem_description: Natural language description of what the code should do
    - code_zip: ZIP file containing the source code to analyze
    
    Returns:
    - JSON response with feature analysis and execution plan suggestions
    """
    try:
        # Validate file type
        if not code_zip.filename.endswith('.zip'):
            raise HTTPException(
                status_code=400,
                detail="File must be a ZIP archive (.zip)"
            )
        
        # Validate file size (default max: 100MB)
        max_size_mb = int(os.getenv("MAX_FILE_SIZE_MB", 100))
        max_size_bytes = max_size_mb * 1024 * 1024
        
        # Read file content
        content = await code_zip.read()
        
        if len(content) > max_size_bytes:
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds maximum allowed size of {max_size_mb}MB"
            )
        
        # Validate problem description
        if not problem_description or not problem_description.strip():
            raise HTTPException(
                status_code=400,
                detail="problem_description cannot be empty"
            )
        
        # TODO: Process the ZIP file and analyze code
        # This will be implemented in subsequent modules:
        # 1. Extract ZIP file (processors module)
        # 2. Parse code structure (processors module)
        # 3. Send to LLM for analysis (llm module)
        # 4. Generate report (generators module)
        
        # Placeholder response structure
        # This will be replaced with actual analysis results
        response = AnalysisResponse(
            feature_analysis=[
                FeatureAnalysis(
                    feature_description="Placeholder feature",
                    implementation_location=[
                        ImplementationLocation(
                            file="placeholder.py",
                            function="placeholder_function",
                            lines="1-10"
                        )
                    ]
                )
            ],
            execution_plan_suggestion="Placeholder execution plan. Full implementation pending."
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "True").lower() == "true"
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug
    )
