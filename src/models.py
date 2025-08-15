"""
Pydantic models for API request/response validation.

This module defines the data structures used throughout the API,
ensuring type safety and automatic validation.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Literal, Optional
from enum import Enum

class MessageRole(str, Enum):
    """Valid roles for chat messages"""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"

class ChatMessage(BaseModel):
    """Individual message in a conversation"""
    role: MessageRole
    content: str = Field(..., min_length=1, max_length=10000)
    
    class Config:
        schema_extra = {
            "example": {
                "role": "user",
                "content": "Explain quantum computing in simple terms"
            }
        }

class ChatRequest(BaseModel):
    """Request payload for chat completion"""
    messages: List[ChatMessage] = Field(..., min_items=1, max_items=50)
    temperature: float = Field(
        default=0.7, 
        ge=0.0, 
        le=2.0,
        description="Controls randomness: 0.0 = deterministic, 2.0 = very random"
    )
    max_tokens: int = Field(
        default=256,
        ge=1,
        le=2048,
        description="Maximum number of tokens to generate"
    )
    
    @validator('messages')
    def validate_messages(cls, v):
        """Ensure messages have valid conversation flow"""
        if not v:
            raise ValueError("At least one message is required")
        
        # Check for alternating user/assistant pattern (optional)
        user_messages = [msg for msg in v if msg.role == MessageRole.USER]
        if not user_messages:
            raise ValueError("At least one user message is required")
        
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "messages": [
                    {"role": "user", "content": "What are the benefits of renewable energy?"}
                ],
                "temperature": 0.7,
                "max_tokens": 200
            }
        }

class ChatResponse(BaseModel):
    """Response from chat completion"""
    response: str = Field(..., description="Generated response from the LLM")
    metadata: Optional[dict] = Field(default=None, description="Additional response metadata")
    
    class Config:
        schema_extra = {
            "example": {
                "response": "Renewable energy offers several key benefits including...",
                "metadata": {
                    "model": "qwen2.5-0.5b-instruct",
                    "tokens_generated": 150
                }
            }
        }

class ErrorResponse(BaseModel):
    """Error response structure"""
    error: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(default=None, description="Specific error code")
    details: Optional[str] = Field(default=None, description="Additional error details")
    
    class Config:
        schema_extra = {
            "example": {
                "error": "Model not available",
                "error_code": "MODEL_NOT_LOADED",
                "details": "The language model is currently loading. Please try again in a moment."
            }
        }

class HealthResponse(BaseModel):
    """Health check response"""
    status: Literal["healthy", "degraded", "unhealthy"]
    model_loaded: bool
    model_info: Optional[dict] = None
    system_info: dict
    timestamp: str
    
    class Config:
        schema_extra = {
            "example": {
                "status": "healthy",
                "model_loaded": True,
                "model_info": {
                    "name": "qwen2.5-0.5b-instruct-q4_k_m.gguf",
                    "size": "350MB",
                    "quantization": "q4_k_m"
                },
                "system_info": {
                    "models_available": 9,
                    "storage_used": "2.1GB"
                },
                "timestamp": "2025-01-15T10:30:00Z"
            }
        }

class ModelLoadResponse(BaseModel):
    """Response from manual model loading"""
    success: bool
    message: str
    model_info: Optional[dict] = None
    
    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "message": "Model loaded successfully",
                "model_info": {
                    "path": "/models/qwen2.5-0.5b-instruct-q4_k_m.gguf",
                    "size": "350MB"
                }
            }
        }
