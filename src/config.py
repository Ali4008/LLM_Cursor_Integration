"""
Configuration settings for the Modal LLM deployment.

This module centralizes all configuration parameters for easy management
and environment-specific customization.
"""

import os
from typing import List, Dict, Any

# Model Configuration
MODEL_CONFIG = {
    "repository": "Qwen/Qwen2.5-0.5B-Instruct-GGUF",
    "file_patterns": ["*.gguf"],
    "storage_path": "/models",
    "preferred_variants": [
        "qwen2.5-0.5b-instruct-q4_k_m.gguf",  # Best quality/speed balance
        "qwen2.5-0.5b-instruct-q4_0.gguf",    # Alternative 4-bit
        "qwen2.5-0.5b-instruct-q3_k_m.gguf",  # Lighter option
        "qwen2.5-0.5b-instruct-q2_k.gguf"     # Fastest option
    ]
}

# LLM Runtime Settings
LLM_CONFIG = {
    "context_length": 2048,     # Token context window
    "thread_count": 4,          # CPU threads for inference
    "verbose": False,           # Disable debug output
    "temperature": 0.7,         # Default creativity level
    "max_tokens": 256          # Default response length
}

# API Configuration
API_CONFIG = {
    "title": "Modal LLM Service",
    "description": "Professional LLM inference API powered by Modal",
    "version": "1.0.0",
    "timeout": 600             # Request timeout in seconds
}

# Modal Platform Settings
MODAL_CONFIG = {
    "app_name": "llm-service",
    "volume_name": "llm-models",
    "cpu_count": 8,
    "min_containers": 1,        # Keep warm for faster response
    "max_containers": 10,       # Scale up to handle load
    "timeout": 600
}

# Environment-specific overrides
def get_config() -> Dict[str, Any]:
    """
    Get configuration with environment-specific overrides.
    
    Returns:
        Dict containing all configuration sections
    """
    config = {
        "model": MODEL_CONFIG,
        "llm": LLM_CONFIG,
        "api": API_CONFIG,
        "modal": MODAL_CONFIG
    }
    
    # Override with environment variables if present
    if os.getenv("LLM_TEMPERATURE"):
        config["llm"]["temperature"] = float(os.getenv("LLM_TEMPERATURE"))
    
    if os.getenv("LLM_MAX_TOKENS"):
        config["llm"]["max_tokens"] = int(os.getenv("LLM_MAX_TOKENS"))
    
    if os.getenv("MODAL_MIN_CONTAINERS"):
        config["modal"]["min_containers"] = int(os.getenv("MODAL_MIN_CONTAINERS"))
    
    return config
