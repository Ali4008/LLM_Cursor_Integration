"""
FastAPI application and route handlers.

This module creates the web API for the LLM service, including
all endpoints and their business logic.
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime
import logging
import traceback
from typing import Union

from .models import (
    ChatRequest, ChatResponse, ErrorResponse,
    HealthResponse, ModelLoadResponse
)
from .llm_manager import get_manager
from .config import get_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.
    
    Returns:
        FastAPI: Configured application instance
    """
    config = get_config()
    api_config = config["api"]
    
    app = FastAPI(
        title=api_config["title"],
        description=api_config["description"],
        version=api_config["version"],
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # Add CORS middleware for web clients
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Get the LLM manager
    manager = get_manager()
    
    @app.get("/", include_in_schema=False)
    async def root():
        """Root endpoint with service information"""
        return {
            "service": api_config["title"],
            "version": api_config["version"],
            "status": "running",
            "endpoints": {
                "health": "/health",
                "chat": "/chat",
                "load_model": "/load_model",
                "docs": "/docs"
            }
        }
    
    @app.get("/health", response_model=HealthResponse)
    async def health_check():
        """
        Health check endpoint for monitoring.
        
        Returns comprehensive system status including model state,
        storage information, and system metrics.
        """
        try:
            model_loaded = manager.is_loaded()
            model_info = manager.get_model_info() if model_loaded else None
            system_info = manager.get_system_info()
            
            # Determine overall health status
            if model_loaded and system_info.get("storage_exists", False):
                status_value = "healthy"
            elif system_info.get("storage_exists", False):
                status_value = "degraded"  # Storage exists but model not loaded
            else:
                status_value = "unhealthy"  # No storage
            
            return HealthResponse(
                status=status_value,
                model_loaded=model_loaded,
                model_info=model_info,
                system_info=system_info,
                timestamp=datetime.utcnow().isoformat()
            )
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return HealthResponse(
                status="unhealthy",
                model_loaded=False,
                system_info={"error": str(e)},
                timestamp=datetime.utcnow().isoformat()
            )
    
    @app.post("/load_model", response_model=ModelLoadResponse)
    async def load_model():
        """
        Manually trigger model loading.
        
        Useful for warming up the service or recovering from errors.
        """
        try:
            logger.info("Manual model loading requested")
            success = manager.load_model()
            
            if success:
                model_info = manager.get_model_info()
                return ModelLoadResponse(
                    success=True,
                    message="Model loaded successfully",
                    model_info=model_info
                )
            else:
                return ModelLoadResponse(
                    success=False,
                    message="Failed to load model. Check logs for details."
                )
                
        except Exception as e:
            logger.error(f"Model loading failed: {e}")
            return ModelLoadResponse(
                success=False,
                message=f"Error loading model: {str(e)}"
            )
    
    @app.post("/chat", response_model=Union[ChatResponse, ErrorResponse])
    async def chat_completion(request: ChatRequest):
        """
        Generate AI responses for chat conversations.
        
        Accepts a conversation history and generates a contextual response
        using the loaded language model.
        """
        try:
            # Ensure model is loaded
            if not manager.is_loaded():
                logger.info("Model not loaded, attempting to load...")
                if not manager.load_model():
                    raise HTTPException(
                        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                        detail="Language model is not available"
                    )
            
            # Extract the latest user message
            user_messages = [msg for msg in request.messages if msg.role == "user"]
            if not user_messages:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No user message found in conversation"
                )
            
            latest_prompt = user_messages[-1].content
            
            # Generate response
            result = manager.generate_response(
                prompt=latest_prompt,
                temperature=request.temperature,
                max_tokens=request.max_tokens
            )
            
            logger.info(f"Generated response ({len(result['response'])} chars)")
            
            return ChatResponse(
                response=result["response"],
                metadata=result["metadata"]
            )
            
        except HTTPException:
            raise  # Re-raise HTTP exceptions as-is
        except Exception as e:
            logger.error(f"Chat completion failed: {e}")
            logger.error(traceback.format_exc())
            
            # Return error response instead of raising exception
            return ErrorResponse(
                error="Internal server error",
                error_code="GENERATION_FAILED",
                details=str(e)
            )
    
    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc):
        """Global exception handler for unhandled errors"""
        logger.error(f"Unhandled exception: {exc}")
        logger.error(traceback.format_exc())
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Internal server error",
                "error_code": "UNHANDLED_EXCEPTION",
                "details": str(exc)
            }
        )
    
    return app

# Create the application instance
app = create_app()
