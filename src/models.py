from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict
from src.constants import ReviewTypeEnum, LanguageEnum, DetailLevelEnum


class CodeReviewRequest(BaseModel):
    """Request model for code review endpoint"""
    code: str = Field(..., description="The source code to be reviewed", min_length=1)
    review_type: ReviewTypeEnum = Field(
        default=ReviewTypeEnum.COMPREHENSIVE,
        description="Type of code review to perform"
    )
    language: LanguageEnum = Field(
        default=LanguageEnum.PYTHON,
        description="Programming language of the code"
    )
    context: Optional[str] = Field(
        None,
        description="Additional context about the code (e.g., module purpose, dependencies)"
    )
    
    @validator("code")
    def validate_code_length(cls, v):
        if len(v) > 10000:
            raise ValueError("Code length must be less than 10,000 characters")
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "code": "def hello():\n    print('Hello, World!')",
                "review_type": "comprehensive",
                "language": "python",
                "context": "Simple greeting function"
            }
        }
    
        
class TestGenerationRequest(BaseModel):
    """Request model for test generation endpoint"""
    code: str = Field(..., description="The source code to generate tests for", min_length=1)
    language: LanguageEnum = Field(
        default=LanguageEnum.PYTHON,
        description="Programming language of the code"
    )
    test_framework: Optional[str] = Field(
        None,
        description="Preferred test framework (e.g., unittest, pytest). If not provided, a default will be chosen."
    )
    
    @validator('code')
    def validate_code_length(cls, v):
        if len(v) > 10000:
            raise ValueError('Code exceeds maximum length of 10000 characters')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "code": """def add(a, b):
                            return a + b""",
                "language": "python",
                "test_framework": "pytest"
            }
        }


class CodeExplanationRequest(BaseModel):
    """Request model for code explanation endpoint"""
    code: str = Field(..., description="Code to explain", min_length=1)
    language: LanguageEnum = Field(
        default=LanguageEnum.PYTHON,
        description="Programming language"
    )
    detail_level: DetailLevelEnum = Field(
        default=DetailLevelEnum.MEDIUM,
        description="Level of detail for explanation"
    )
    
    @validator('code')
    def validate_code_length(cls, v):
        if len(v) > 10000:
            raise ValueError('Code exceeds maximum length of 10000 characters')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "code": "def fibonacci(n):\n    if n <= 1:\n        return n\n    return fibonacci(n-1) + fibonacci(n-2)",
                "language": "python",
                "detail_level": "medium"
            }
        }


class RefactoringRequest(BaseModel):
    """Request model for refactoring suggestions endpoint"""
    code: str = Field(..., description="Code to refactor", min_length=1)
    language: LanguageEnum = Field(
        default=LanguageEnum.PYTHON,
        description="Programming language"
    )
    focus_areas: Optional[List[str]] = Field(
        None,
        description="Specific areas to focus on (e.g., readability, performance)"
    )
    
    @validator('code')
    def validate_code_length(cls, v):
        if len(v) > 15000:
            raise ValueError('Code exceeds maximum length of 15000 characters')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "code": "def calc(x, y, z):\n    result = x + y + z\n    return result",
                "language": "python",
                "focus_areas": ["readability", "performance"]
            }
        }


class BugDetectionRequest(BaseModel):
    """Request model for bug detection endpoint"""
    code: str = Field(..., description="Code to analyze for bugs", min_length=1)
    language: LanguageEnum = Field(
        default=LanguageEnum.PYTHON,
        description="Programming language"
    )
    error_message: Optional[str] = Field(
        None,
        description="Error message if available"
    )
    
    @validator('code')
    def validate_code_length(cls, v):
        if len(v) > 15000:
            raise ValueError('Code exceeds maximum length of 15000 characters')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "code": "def divide(a, b):\n    return a / b",
                "language": "python",
                "error_message": "ZeroDivisionError: division by zero"
            }
        }


class CodeAnalysisRequest(BaseModel):
    """Request model for code analysis endpoint"""
    code: str = Field(..., description="Code to analyze", min_length=1)
    language: LanguageEnum = Field(
        default=LanguageEnum.PYTHON,
        description="Programming language"
    )
    
    @validator('code')
    def validate_code_length(cls, v):
        if len(v) > 15000:
            raise ValueError('Code exceeds maximum length of 15000 characters')
        return v


# Response Models definitions start here

class UsageInfo(BaseModel):
    """Token usage information"""
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class FunctionInfo(BaseModel):
    """Information about a function"""
    name: str
    line_start: int
    line_end: int
    args: List[str]
    has_docstring: bool


class ClassInfo(BaseModel):
    """Information about a class"""
    name: str
    line_start: int
    line_end: int
    methods: List[str]
    has_docstring: bool


class LineCount(BaseModel):
    """Line count statistics"""
    total: int
    code: int
    comments: int
    blank: int


class CodeReviewResponse(BaseModel):
    """Response model for code review"""
    review: str = Field(..., description="The code review content")
    review_type: str = Field(..., description="Type of review performed")
    usage: UsageInfo = Field(..., description="Token usage information")
    model: str = Field(..., description="Model used for review")
    
    class Config:
        json_schema_extra = {
            "example": {
                "review": "Overall Assessment: The code is functional but can be improved...",
                "review_type": "comprehensive",
                "usage": {
                    "prompt_tokens": 150,
                    "completion_tokens": 400,
                    "total_tokens": 550
                },
                "model": "gpt-4-turbo-preview"
            }
        }


class TestGenerationResponse(BaseModel):
    """Response model for test generation"""
    tests: str = Field(..., description="Generated test code")
    test_framework: str = Field(..., description="Framework used")
    usage: UsageInfo
    model: str


class CodeExplanationResponse(BaseModel):
    """Response model for code explanation"""
    explanation: str = Field(..., description="Code explanation")
    detail_level: str = Field(..., description="Detail level of explanation")
    usage: UsageInfo
    model: str


class RefactoringResponse(BaseModel):
    """Response model for refactoring suggestions"""
    suggestions: str = Field(..., description="Refactoring suggestions")
    focus_areas: Optional[List[str]] = Field(None, description="Areas focused on")
    usage: UsageInfo
    model: str


class BugDetectionResponse(BaseModel):
    """Response model for bug detection"""
    analysis: str = Field(..., description="Bug analysis and fixes")
    usage: UsageInfo
    model: str


class CodeAnalysisResponse(BaseModel):
    """Response model for code analysis"""
    syntax_valid: bool = Field(..., description="Whether syntax is valid")
    syntax_error: Optional[str] = Field(None, description="Syntax error if any")
    line_counts: LineCount = Field(..., description="Line count statistics")
    estimated_tokens: int = Field(..., description="Estimated token count")
    functions: List[FunctionInfo] = Field(..., description="Functions found in code")
    classes: List[ClassInfo] = Field(..., description="Classes found in code")
    
    class Config:
        json_schema_extra = {
            "example": {
                "syntax_valid": True,
                "syntax_error": None,
                "line_counts": {
                    "total": 10,
                    "code": 7,
                    "comments": 2,
                    "blank": 1
                },
                "estimated_tokens": 50,
                "functions": [
                    {
                        "name": "hello",
                        "line_start": 1,
                        "line_end": 2,
                        "args": [],
                        "has_docstring": False
                    }
                ],
                "classes": []
            }
        }


class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str
    version: str
    message: str


class ErrorResponse(BaseModel):
    """Response model for errors"""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Additional error details")