"""
API Routes for Code Review Assistant
"""
from fastapi import APIRouter, HTTPException, status
from src.models import *
from src.llm_handler import get_llm_handler
from src.prompt_templates import PromptTemplates, ReviewType, get_system_prompt
from src.utils import get_file_info, CodeValidator
import logging

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/v1", tags=["code-review"])


@router.post(
    "/review",
    response_model=CodeReviewResponse,
    summary="Review Code",
    description="Perform a comprehensive code review based on specified review type"
)
async def review_code(request: CodeReviewRequest):
    """
    Review code with AI assistance
    
    - **code**: Code to review
    - **review_type**: Type of review (comprehensive, security, performance, etc.)
    - **language**: Programming language
    - **context**: Optional context about the code
    """
    try:
        # Validate Python syntax if applicable
        if request.language.value == "python":
            validator = CodeValidator()
            is_valid, error = validator.validate_python_syntax(request.code)
            if not is_valid:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid Python syntax: {error}"
                )
        
        # Get LLM handler
        handler = get_llm_handler()
        review_type = request.review_type
        
        logger.info(f"Reviewing code with review type: {review_type}")
        
        # Get prompts
        system_prompt = get_system_prompt(review_type)
        
        logger.info(f"System prompt for review type {review_type}: \n{system_prompt}")
        
        user_prompt = PromptTemplates.get_code_review_prompt(
            code=request.code,
            review_type=review_type,
            language=request.language.value,
            context=request.context
        )
        
        logger.info(f"User prompt generated for review.")
        
        # Generate review
        response = await handler.generate_completion(
            prompt=user_prompt,
            system_prompt=system_prompt
        )
        
        logger.info(f"Review generated successfully.")
        
        return CodeReviewResponse(
            review=response["content"],
            review_type=request.review_type.value,
            usage=UsageInfo(**response["usage"]),
            model=response["model"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in review_code: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing review: {str(e)}"
        )


@router.post(
    "/generate-tests",
    response_model=TestGenerationResponse,
    summary="Generate Unit Tests",
    description="Generate comprehensive unit tests for the provided code"
)
async def generate_tests(request: TestGenerationRequest):
    """
    Generate unit tests for code
    
    - **code**: Code to generate tests for
    - **language**: Programming language
    - **test_framework**: Testing framework (e.g., pytest, unittest)
    """
    try:
        # Validate syntax
        if request.language.value == "python":
            validator = CodeValidator()
            is_valid, error = validator.validate_python_syntax(request.code)
            if not is_valid:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid Python syntax: {error}"
                )
        
        handler = get_llm_handler()
        
        prompts = PromptTemplates.get_test_generation_prompt(
            code=request.code,
            language=request.language.value,
            test_framework=request.test_framework
        )
        
        response = await handler.generate_completion(
            prompt=prompts["user"],
            system_prompt=prompts["system"]
        )
        
        return TestGenerationResponse(
            tests=response["content"],
            test_framework=request.test_framework,
            usage=UsageInfo(**response["usage"]),
            model=response["model"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate_tests: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating tests: {str(e)}"
        )


@router.post(
    "/explain",
    response_model=CodeExplanationResponse,
    summary="Explain Code",
    description="Get a detailed explanation of how the code works"
)
async def explain_code(request: CodeExplanationRequest):
    """
    Explain code in detail
    
    - **code**: Code to explain
    - **language**: Programming language
    - **detail_level**: Level of detail (beginner, medium, advanced)
    """
    try:
        handler = get_llm_handler()
        
        prompts = PromptTemplates.get_code_explanation_prompt(
            code=request.code,
            language=request.language.value,
            detail_level=request.detail_level.value
        )
        
        response = await handler.generate_completion(
            prompt=prompts["user"],
            system_prompt=prompts["system"]
        )
        
        return CodeExplanationResponse(
            explanation=response["content"],
            detail_level=request.detail_level.value,
            usage=UsageInfo(**response["usage"]),
            model=response["model"]
        )
        
    except Exception as e:
        logger.error(f"Error in explain_code: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error explaining code: {str(e)}"
        )


@router.post(
    "/refactor",
    response_model=RefactoringResponse,
    summary="Get Refactoring Suggestions",
    description="Get suggestions for improving code quality through refactoring"
)
async def suggest_refactoring(request: RefactoringRequest):
    """
    Get refactoring suggestions
    
    - **code**: Code to refactor
    - **language**: Programming language
    - **focus_areas**: Specific areas to focus on (optional)
    """
    try:
        if request.language.value == "python":
            validator = CodeValidator()
            is_valid, error = validator.validate_python_syntax(request.code)
            if not is_valid:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid Python syntax: {error}"
                )
        
        handler = get_llm_handler()
        
        prompts = PromptTemplates.get_refactoring_prompt(
            code=request.code,
            language=request.language.value,
            focus_areas=request.focus_areas
        )
        
        response = await handler.generate_completion(
            prompt=prompts["user"],
            system_prompt=prompts["system"]
        )
        
        return RefactoringResponse(
            suggestions=response["content"],
            focus_areas=request.focus_areas,
            usage=UsageInfo(**response["usage"]),
            model=response["model"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in suggest_refactoring: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating refactoring suggestions: {str(e)}"
        )


@router.post(
    "/detect-bugs",
    response_model=BugDetectionResponse,
    summary="Detect and Fix Bugs",
    description="Identify potential bugs and provide fixes"
)
async def detect_bugs(request: BugDetectionRequest):
    """
    Detect and fix bugs in code
    
    - **code**: Code to analyze
    - **language**: Programming language
    - **error_message**: Optional error message to help with diagnosis
    """
    try:
        handler = get_llm_handler()
        
        prompts = PromptTemplates.get_bug_detection_prompt(
            code=request.code,
            language=request.language.value,
            error_message=request.error_message
        )
        
        response = await handler.generate_completion(
            prompt=prompts["user"],
            system_prompt=prompts["system"]
        )
        
        return BugDetectionResponse(
            analysis=response["content"],
            usage=UsageInfo(**response["usage"]),
            model=response["model"]
        )
        
    except Exception as e:
        logger.error(f"Error in detect_bugs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error detecting bugs: {str(e)}"
        )


@router.post(
    "/analyze",
    response_model=CodeAnalysisResponse,
    summary="Analyze Code Metrics",
    description="Get static analysis metrics without AI review"
)
async def analyze_code(request: CodeAnalysisRequest):
    """
    Analyze code and return metrics (no AI processing)
    
    - **code**: Code to analyze
    - **language**: Programming language
    
    Returns syntax validation, line counts, functions, classes, etc.
    """
    try:
        info = get_file_info(request.code, request.language.value)
        
        return CodeAnalysisResponse(
            syntax_valid=info.get("syntax_valid", True),
            syntax_error=info.get("syntax_error"),
            line_counts=info["line_counts"],
            estimated_tokens=info["estimated_tokens"],
            functions=info["functions"],
            classes=info["classes"]
        )
        
    except Exception as e:
        logger.error(f"Error in analyze_code: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing code: {str(e)}"
        )


@router.post(
    "/complexity",
    response_model=CodeReviewResponse,
    summary="Analyze Code Complexity",
    description="Get detailed complexity analysis including Big O notation"
)
async def analyze_complexity(request: CodeAnalysisRequest):
    """
    Analyze algorithmic complexity of code
    
    - **code**: Code to analyze
    - **language**: Programming language
    
    Returns time/space complexity analysis
    """
    try:
        handler = get_llm_handler()
        
        prompts = PromptTemplates.get_complexity_analysis_prompt(
            code=request.code,
            language=request.language.value
        )
        
        response = await handler.generate_completion(
            prompt=prompts["user"],
            system_prompt=prompts["system"]
        )
        
        return CodeReviewResponse(
            review=response["content"],
            review_type="complexity",
            usage=UsageInfo(**response["usage"]),
            model=response["model"]
        )
        
    except Exception as e:
        logger.error(f"Error in analyze_complexity: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing complexity: {str(e)}"
        )