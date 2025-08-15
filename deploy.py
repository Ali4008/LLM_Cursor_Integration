"""
Modal deployment script for the LLM service.

This script deploys the entire LLM service to Modal's serverless platform,
including model downloading and the FastAPI web application.
"""

import modal
from typing import Optional

# Default configuration (overridden by src.config when available)
DEFAULT_CONFIG = {
    "modal": {
        "app_name": "llm-service",
        "volume_name": "llm-models", 
        "cpu_count": 8,
        "min_containers": 1,
        "max_containers": 10,
        "timeout": 600
    }
}

# Create Modal app and persistent volume
app = modal.App(DEFAULT_CONFIG["modal"]["app_name"])
volume = modal.Volume.from_name(DEFAULT_CONFIG["modal"]["volume_name"], create_if_missing=True)

# Define the container image with all dependencies
image = (
    modal.Image.debian_slim()
    .pip_install([
        "modal>=1.1.1",
        "fastapi>=0.116.1", 
        "uvicorn>=0.35.0",
        "pydantic>=2.11.7",
        "huggingface_hub>=0.34.4",
        "httpx>=0.24.0"
    ])
    .pip_install(
        "llama-cpp-python>=0.3.15",
        extra_index_url="https://abetlen.github.io/llama-cpp-python/whl/cpu"
    )
)

# Global model instance (module level)
llm_instance: Optional[object] = None

@app.function(
    image=image,
    volumes={"/models": volume},
    timeout=DEFAULT_CONFIG["modal"]["timeout"]
)
def download_models():
    """
    Download LLM models to persistent storage.
    
    This function runs once to populate the Modal volume with
    the required model files from HuggingFace.
    
    Returns:
        str: Success message with download details
    """
    import os
    from huggingface_hub import snapshot_download
    
    # Model configuration
    MODEL_REPO = "Qwen/Qwen2.5-0.5B-Instruct-GGUF"
    ALLOW_PATTERNS = ["*.gguf"]
    TARGET_DIR = "/models"
    
    try:
        print(f"Starting download from {MODEL_REPO}...")
        os.makedirs(TARGET_DIR, exist_ok=True)
        
        snapshot_download(
            repo_id=MODEL_REPO,
            local_dir=TARGET_DIR,
            local_dir_use_symlinks=False,
            allow_patterns=ALLOW_PATTERNS
        )
        
        # List downloaded files
        downloaded_files = os.listdir(TARGET_DIR)
        gguf_files = [f for f in downloaded_files if f.endswith(".gguf")]
        
        print(f"Downloaded files: {downloaded_files}")
        print(f"GGUF models: {gguf_files}")
        
        if gguf_files:
            result = f"Successfully downloaded {len(gguf_files)} model files: {', '.join(gguf_files)}"
            print(result)
            return result
        else:
            raise RuntimeError(f"No GGUF model files found. Available files: {downloaded_files}")
            
    except Exception as e:
        print(f"Download failed: {e}")
        raise

@app.function(
    image=image,
    volumes={"/models": volume},
    cpu=DEFAULT_CONFIG["modal"]["cpu_count"],
    min_containers=DEFAULT_CONFIG["modal"]["min_containers"],
    max_containers=DEFAULT_CONFIG["modal"]["max_containers"],
    timeout=DEFAULT_CONFIG["modal"]["timeout"]
)
@modal.asgi_app()
def web_app():
    """
    Create and serve the FastAPI web application.
    
    This function creates the main web interface for the LLM service,
    handling all API endpoints and business logic.
    
    Returns:
        FastAPI: Configured application instance
    """
    import os
    import traceback
    from typing import List, Literal, Optional
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel, Field
    from llama_cpp import Llama
    
    # Pydantic models
    class ChatMessage(BaseModel):
        role: Literal["system", "user", "assistant"]
        content: str

    class ChatRequest(BaseModel):
        messages: List[ChatMessage]
        temperature: float = Field(default=0.7, ge=0.0, le=2.0)
        max_tokens: int = Field(default=256, ge=1, le=2048)

    class ChatResponse(BaseModel):
        response: str
        metadata: Optional[dict] = None

    class HealthResponse(BaseModel):
        status: str
        model_loaded: bool
        model_info: Optional[dict] = None
        system_info: Optional[dict] = None
        timestamp: str

    class ModelLoadResponse(BaseModel):
        success: bool
        message: str

    # OpenAI-compatible models
    class OpenAIMessage(BaseModel):
        role: str
        content: str

    class OpenAIChatRequest(BaseModel):
        model: str = "qwen2.5-0.5b-instruct"
        messages: List[OpenAIMessage]
        temperature: Optional[float] = Field(default=0.7, ge=0.0, le=2.0)
        max_tokens: Optional[int] = Field(default=256, ge=1, le=2048)
        stream: Optional[bool] = False
        # Allow extra fields that Cursor might send
        top_p: Optional[float] = None
        n: Optional[int] = None
        stop: Optional[List[str]] = None
        presence_penalty: Optional[float] = None
        frequency_penalty: Optional[float] = None
        user: Optional[str] = None
        
        class Config:
            extra = "allow"  # Allow any additional fields

    class OpenAIChoice(BaseModel):
        index: int
        message: OpenAIMessage
        finish_reason: str

    class OpenAIUsage(BaseModel):
        prompt_tokens: int
        completion_tokens: int
        total_tokens: int

    class OpenAIChatResponse(BaseModel):
        id: str
        object: str = "chat.completion"
        created: int
        model: str
        choices: List[OpenAIChoice]
        usage: OpenAIUsage

    class OpenAIModel(BaseModel):
        id: str
        object: str = "model"
        created: int
        owned_by: str

    class OpenAIModelsResponse(BaseModel):
        object: str = "list"
        data: List[OpenAIModel]
    
    # Create FastAPI app
    app = FastAPI(
        title="Modal LLM Service",
        description="High-performance LLM inference service",
        version="1.0.0"
    )
    
    # Add CORS middleware for Cursor IDE integration
    from fastapi.middleware.cors import CORSMiddleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Allows all origins
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],  # Specific methods
        allow_headers=["*"],  # Allows all headers
        expose_headers=["*"]  # Expose all headers
    )
    
    def load_model() -> bool:
        """Load the LLM model from the models directory."""
        global llm_instance
        
        try:
            print("Starting model loading process...")
            model_dir = "/models"
            
            if not os.path.exists(model_dir):
                print(f"Models directory does not exist: {model_dir}")
                return False
            
            all_files = os.listdir(model_dir)
            print(f"Files in {model_dir}: {all_files}")
            
            # Preferred model variants in order of preference
            preferred_models = [
                "qwen2.5-0.5b-instruct-q4_k_m.gguf",
                "qwen2.5-0.5b-instruct-q4_0.gguf", 
                "qwen2.5-0.5b-instruct-q3_k_m.gguf",
                "qwen2.5-0.5b-instruct-q2_k.gguf"
            ]
            
            model_path = None
            for preferred in preferred_models:
                potential_path = os.path.join(model_dir, preferred)
                if os.path.exists(potential_path):
                    model_path = potential_path
                    print(f"Found preferred model: {preferred}")
                    break
            
            if not model_path:
                # Fallback to any GGUF file
                gguf_files = [f for f in all_files if f.endswith(".gguf")]
                print(f"GGUF files found: {gguf_files}")
                
                if not gguf_files:
                    print("No GGUF model files found in /models")
                    return False
                
                model_path = os.path.join(model_dir, gguf_files[0])
                print(f"Using fallback model: {gguf_files[0]}")
            
            print(f"Loading model from: {model_path}")
            llm_instance = Llama(
                model_path=model_path,
                n_ctx=2048,
                n_threads=4,
                verbose=False
            )
            print("Model loaded successfully!")
            return True
            
        except Exception as e:
            error_details = traceback.format_exc()
            print(f"Error loading model: {e}")
            print(f"Full traceback: {error_details}")
            return False
    
    # API endpoints
    @app.get("/health", response_model=HealthResponse)
    async def health():
        """Health check endpoint."""
        import datetime
        
        models_dir_exists = os.path.exists("/models")
        files_in_models = os.listdir("/models") if models_dir_exists else []
        
        return HealthResponse(
            status="healthy" if llm_instance is not None else "loading",
            model_loaded=llm_instance is not None,
            model_info={
                "loaded": llm_instance is not None,
                "model_files_available": len([f for f in files_in_models if f.endswith(".gguf")])
            },
            system_info={
                "models_dir_exists": models_dir_exists,
                "files_in_models": files_in_models,
                "storage_used": "N/A"
            },
            timestamp=datetime.datetime.utcnow().isoformat() + "Z"
        )
    
    @app.get("/")
    async def root():
        """Root endpoint for API discovery."""
        return {
            "message": "LLM Service is running",
            "service": "Cursor IDE Compatible LLM",
            "endpoints": {
                "health": "/health",
                "models": "/v1/models", 
                "chat": "/v1/chat/completions",
                "internal_chat": "/chat"
            }
        }
    
    @app.get("/v1")
    async def v1_root():
        """V1 API root for debugging."""
        return {
            "message": "OpenAI-compatible API v1",
            "endpoints": {
                "models": "/v1/models",
                "chat_completions": "/v1/chat/completions"
            }
        }
    
    @app.options("/v1/chat/completions")
    async def options_chat_completions():
        """Handle preflight OPTIONS requests for CORS."""
        from fastapi.responses import Response
        return Response(
            status_code=204,  # 204 is conventional for preflight
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type, Authorization, Accept, User-Agent",
                "Access-Control-Allow-Credentials": "true",
                "Access-Control-Max-Age": "86400"
            }
        )
    
    @app.options("/v1/models")
    async def options_models():
        """Handle preflight OPTIONS requests for models endpoint."""
        from fastapi.responses import Response
        return Response(
            status_code=204,
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type, Authorization, Accept, User-Agent",
                "Access-Control-Allow-Credentials": "true",
                "Access-Control-Max-Age": "86400"
            }
        )
    
    @app.post("/load_model", response_model=ModelLoadResponse)
    async def load_model_endpoint():
        """Manually trigger model loading."""
        success = load_model()
        return ModelLoadResponse(
            success=success,
            message="Model loaded successfully" if success else "Failed to load model"
        )
    
    @app.post("/chat", response_model=ChatResponse)
    async def chat(request: ChatRequest):
        """Chat completion endpoint."""
        global llm_instance
        
        try:
            # Auto-load model if not loaded
            if llm_instance is None:
                print("Model not loaded, attempting to load...")
                load_success = load_model()
                if not load_success:
                    raise HTTPException(status_code=500, detail="Failed to load model")
            
            if llm_instance is None:
                raise HTTPException(status_code=500, detail="Model still not loaded after loading attempt")
            
            # Extract prompt from messages
            prompt = request.messages[-1].content if request.messages else "Hello!"
            formatted_prompt = f"User: {prompt}\nAssistant:"
            
            # Generate response
            output = llm_instance(
                prompt=formatted_prompt,
                max_tokens=request.max_tokens,
                temperature=request.temperature,
                stop=["User:", "\n\n"]
            )
            
            response_text = output["choices"][0]["text"].strip()
            
            return ChatResponse(
                response=response_text,
                metadata={
                    "model": "qwen2.5-0.5b-instruct",
                    "tokens_generated": len(response_text.split()),
                    "temperature": request.temperature
                }
            )
            
        except HTTPException:
            raise
        except Exception as e:
            error_details = traceback.format_exc()
            print(f"Error in chat endpoint: {error_details}")
            raise HTTPException(status_code=500, detail=f"Chat generation failed: {str(e)}")
    
    # OpenAI-compatible endpoints for Cursor IDE integration
    @app.get("/v1/models")
    async def list_models():
        """OpenAI-compatible models endpoint for Cursor IDE."""
        import time
        
        models_data = {
            "object": "list",
            "data": [
                {
                    "id": "qwen2.5-0.5b-instruct",
                    "object": "model",
                    "created": int(time.time()),
                    "owned_by": "modal-llm-service"
                }
            ]
        }
        
        from fastapi.responses import JSONResponse
        return JSONResponse(
            content=models_data,
            status_code=200,
            headers={
                "Content-Type": "application/json; charset=utf-8",
                "Access-Control-Allow-Origin": "*",
                "Cache-Control": "no-cache"
            }
        )
    
    @app.post("/v1/chat/completions", response_model=OpenAIChatResponse)
    async def openai_chat_completions(request: OpenAIChatRequest):
        """OpenAI-compatible chat completions endpoint for Cursor IDE."""
        import time
        import uuid
        
        try:
            # Convert OpenAI format to our internal format
            if request.messages:
                # Just use the last user message for simplicity
                last_user_message = None
                for msg in reversed(request.messages):
                    if msg.role == "user":
                        last_user_message = msg.content
                        break
                
                if not last_user_message:
                    last_user_message = "Hello"
            else:
                last_user_message = "Hello"
            
            # Ensure model is loaded
            if llm_instance is None:
                print("Model not loaded, attempting to load...")
                load_success = load_model()
                if not load_success:
                    raise HTTPException(status_code=500, detail="Failed to load model")
            
            if llm_instance is None:
                raise HTTPException(status_code=500, detail="Model still not loaded after loading attempt")
            
            # Generate response directly using the LLM
            formatted_prompt = f"User: {last_user_message}\nAssistant:"
            
            # Use defaults if values are None
            max_tokens = request.max_tokens or 256
            temperature = request.temperature or 0.7
            
            output = llm_instance(
                prompt=formatted_prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                stop=["User:", "\n\n"]
            )
            
            response_text = output["choices"][0]["text"].strip()
            
            # Ensure we have a response (prevent empty responses)
            if not response_text:
                response_text = "I apologize, but I wasn't able to generate a response. Please try again."
            
            # Calculate token usage (approximate)
            prompt_tokens = len(last_user_message.split())
            completion_tokens = len(response_text.split())
            
            # If the client requested streaming, return SSE stream like OpenAI
            if bool(request.stream):
                from fastapi.responses import StreamingResponse

                completion_id = f"chatcmpl-{str(uuid.uuid4())[:8]}"
                created_ts = int(time.time())
                model_name = request.model

                def sse_event(payload: dict) -> bytes:
                    import json as _json
                    return ("data: " + _json.dumps(payload) + "\n\n").encode("utf-8")

                def stream_generator():
                    # Initial chunk with role (matches OpenAI behavior)
                    yield sse_event({
                        "id": completion_id,
                        "object": "chat.completion.chunk",
                        "created": created_ts,
                        "model": model_name,
                        "choices": [
                            {
                                "index": 0,
                                "delta": {"role": "assistant"},
                                "finish_reason": None
                            }
                        ]
                    })

                    # Stream content in small chunks
                    chunk_size = 20
                    for i in range(0, len(response_text), chunk_size):
                        content_chunk = response_text[i:i+chunk_size]
                        yield sse_event({
                            "id": completion_id,
                            "object": "chat.completion.chunk",
                            "created": created_ts,
                            "model": model_name,
                            "choices": [
                                {
                                    "index": 0,
                                    "delta": {"content": content_chunk},
                                    "finish_reason": None
                                }
                            ]
                        })

                    # Final chunk indicating stop
                    yield sse_event({
                        "id": completion_id,
                        "object": "chat.completion.chunk",
                        "created": created_ts,
                        "model": model_name,
                        "choices": [
                            {
                                "index": 0,
                                "delta": {},
                                "finish_reason": "stop"
                            }
                        ]
                    })

                    # OpenAI sends a terminal [DONE] token
                    yield b"data: [DONE]\n\n"

                return StreamingResponse(
                    stream_generator(),
                    media_type="text/event-stream",
                    headers={
                        "Cache-Control": "no-cache",
                        "Connection": "keep-alive",
                        "Access-Control-Allow-Origin": "*"
                    }
                )

            # Non-streaming: Create response exactly like OpenAI
            response_dict = {
                "id": f"chatcmpl-{str(uuid.uuid4())[:8]}",
                "object": "chat.completion",
                "created": int(time.time()),
                "model": request.model,
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": response_text
                        },
                        "finish_reason": "stop"
                    }
                ],
                "usage": {
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "total_tokens": prompt_tokens + completion_tokens
                }
            }

            # Return with proper headers - exactly like OpenAI
            from fastapi.responses import JSONResponse
            return JSONResponse(
                content=response_dict,
                status_code=200,
                headers={
                    "Content-Type": "application/json; charset=utf-8",
                    "Cache-Control": "no-cache, no-store, must-revalidate",
                    "Access-Control-Allow-Origin": "*"
                }
            )
            
        except HTTPException:
            raise
        except Exception as e:
            error_details = traceback.format_exc()
            print(f"Error in OpenAI chat endpoint: {error_details}")
            raise HTTPException(status_code=500, detail=f"Chat generation failed: {str(e)}")
    
    return app

# Health check function for monitoring
@app.function(
    image=image,
    volumes={"/models": volume}
)
def health_check():
    """
    Standalone health check for monitoring systems.
    
    Returns:
        dict: Health status information
    """
    import os
    import datetime
    
    try:
        models_dir = "/models"
        models_dir_exists = os.path.exists(models_dir)
        
        if models_dir_exists:
            files_in_models = os.listdir(models_dir)
            gguf_files = [f for f in files_in_models if f.endswith(".gguf")]
        else:
            files_in_models = []
            gguf_files = []
        
        return {
            "status": "healthy" if models_dir_exists and gguf_files else "unhealthy",
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
            "system_info": {
                "storage_exists": models_dir_exists,
                "files_available": len(files_in_models),
                "model_files": len(gguf_files),
                "model_list": gguf_files
            }
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
        }

# CLI command for easy local testing
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "download":
            print("Downloading models...")
            # This would be run with: modal run deploy.py::download_models
            print("Run: modal run deploy.py::download_models")
            
        elif command == "deploy":
            print("Deploying application...")
            # This would be run with: modal deploy deploy.py
            print("Run: modal deploy deploy.py")
            
        elif command == "health":
            print("Checking health...")
            # This would be run with: modal run deploy.py::health_check
            print("Run: modal run deploy.py::health_check")
            
        else:
            print("Unknown command. Available commands: download, deploy, health")
    else:
        print("Modal LLM Service Deployment")
        print("\nAvailable commands:")
        print("  python deploy.py download  - Download models")
        print("  python deploy.py deploy    - Deploy application")  
        print("  python deploy.py health    - Check health")
        print("\nActual deployment commands:")
        print("  modal run deploy.py::download_models")
        print("  modal deploy deploy.py")
        print("  modal run deploy.py::health_check")