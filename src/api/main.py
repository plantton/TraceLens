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

from src.processors import CodeProcessor
from src.llm import LLMService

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
        
        # Process the ZIP file and extract code structure
        code_processor = CodeProcessor()
        try:
            code_structure = code_processor.process_zip(content)
            
            # Log processing results
            print(f"Processed {code_structure.total_files} files")
            print(f"Languages detected: {[lang.value for lang in code_structure.languages]}")
            print(f"Total lines: {code_structure.total_lines}")
            
            # Initialize LLM service
            llm_provider = os.getenv("LLM_PROVIDER", "gemini").lower()
            llm_model = os.getenv("LLM_MODEL", None)
            
            # Try to use LLM for analysis
            try:
                llm_service = LLMService(
                    provider=llm_provider,
                    api_key=os.getenv(f"{llm_provider.upper()}_API_KEY"),
                    model=llm_model
                )
                
                if llm_service.is_available():
                    print(f"Using LLM provider: {llm_provider}")
                    # Analyze code with LLM
                    analysis_result = llm_service.analyze_code_sync(
                        problem_description,
                        code_structure
                    )
                    
                    # Convert to response format
                    feature_analyses = []
                    for feature_data in analysis_result.get("feature_analysis", []):
                        locations = []
                        for loc_data in feature_data.get("implementation_location", []):
                            locations.append(
                                ImplementationLocation(
                                    file=loc_data.get("file", ""),
                                    function=loc_data.get("function"),
                                    lines=loc_data.get("lines", "")
                                )
                            )
                        
                        feature_analyses.append(
                            FeatureAnalysis(
                                feature_description=feature_data.get("feature_description", ""),
                                implementation_location=locations
                            )
                        )
                    
                    response = AnalysisResponse(
                        feature_analysis=feature_analyses,
                        execution_plan_suggestion=analysis_result.get(
                            "execution_plan_suggestion",
                            "Unable to generate execution plan."
                        )
                    )
                    
                    return response
                else:
                    print("Warning: LLM service not available, using fallback analysis")
            except Exception as e:
                print(f"Warning: LLM analysis failed: {e}, using fallback analysis")
            
            # Fallback: Basic code structure analysis without LLM
            feature_locations = []
            for code_file in code_structure.files[:10]:  # Limit to first 10 files
                for func in code_file.get_all_functions():
                    feature_locations.append(
                        ImplementationLocation(
                            file=code_file.relative_path,
                            function=func.name,
                            lines=str(func.location)
                        )
                    )
            
            if not feature_locations:
                # If no functions found, at least show file structure
                for code_file in code_structure.files[:5]:
                    feature_locations.append(
                        ImplementationLocation(
                            file=code_file.relative_path,
                            function=None,
                            lines=f"1-{code_file.total_lines}"
                        )
                    )
            
            response = AnalysisResponse(
                feature_analysis=[
                    FeatureAnalysis(
                        feature_description=f"Code structure analysis: {code_structure.total_files} files found",
                        implementation_location=feature_locations[:20]  # Limit to 20 locations
                    )
                ],
                execution_plan_suggestion=(
                    f"Project contains {code_structure.total_files} code files "
                    f"in {len(code_structure.languages)} language(s): "
                    f"{', '.join([lang.value for lang in code_structure.languages])}. "
                    "LLM analysis was not available. Please configure LLM_API_KEY environment variable."
                )
            )
            
            return response
            
        except ValueError as e:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid ZIP file: {str(e)}"
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to process code: {str(e)}"
            )
        finally:
            code_processor.cleanup()
        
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
