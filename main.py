"""
Main FastAPI Application for Code Review Assistant
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from src.routes import router
from src.models import HealthResponse, ErrorResponse
import logging
import os
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Code Review Assistant API",
    description="AI-powered code review and analysis API built with OpenAI GPT",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception Handlers

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    logger.error(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation Error",
            "message": "Invalid request data",
            "detail": exc.errors()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred",
            "detail": str(exc) if os.getenv("DEBUG", "false").lower() == "true" else None
        }
    )


# Middleware for request logging

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests"""
    start_time = datetime.now()
    
    # Log request
    logger.info(f"Request: {request.method} {request.url.path}")
    
    # Process request
    response = await call_next(request)
    
    # Log response
    duration = (datetime.now() - start_time).total_seconds()
    logger.info(
        f"Response: {request.method} {request.url.path} - "
        f"Status: {response.status_code} - Duration: {duration:.3f}s"
    )
    
    return response


# Include routers
app.include_router(router)


# Root endpoints

@app.get(
    "/",
    response_model=HealthResponse,
    tags=["health"],
    summary="Root Endpoint"
)
async def root():
    """Welcome endpoint"""
    return HealthResponse(
        status="online",
        version="1.0.0",
        message="Code Review Assistant API is running. Visit /docs for API documentation."
    )


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["health"],
    summary="Health Check"
)
async def health_check():
    """Health check endpoint"""
    try:
        # Verify OpenAI API key is set
        if not os.getenv("OPENAI_API_KEY"):
            return JSONResponse(
                status_code=503,
                content={
                    "status": "unhealthy",
                    "version": "1.0.0",
                    "message": "OpenAI API key not configured"
                }
            )
        
        return HealthResponse(
            status="healthy",
            version="1.0.0",
            message="All systems operational"
        )
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "version": "1.0.0",
                "message": f"Health check failed: {str(e)}"
            }
        )


# Startup and shutdown events

@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    logger.info("=" * 60)
    logger.info("Code Review Assistant API Starting...")
    logger.info("=" * 60)
    logger.info(f"OpenAI Model: {os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')}")
    logger.info(f"Temperature: {os.getenv('TEMPERATURE', '0.3')}")
    logger.info(f"Max Tokens: {os.getenv('MAX_TOKENS', '4000')}")
    logger.info("=" * 60)
    
    # Verify API key is set
    if not os.getenv("OPENAI_API_KEY"):
        logger.warning("⚠️  WARNING: OPENAI_API_KEY not set!")
    else:
        logger.info("✓ OpenAI API key configured")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    logger.info("Code Review Assistant API Shutting down...")


if __name__ == "__main__":
    import uvicorn
    
    # Run the application
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Enable auto-reload for development
        log_level="info"
    )