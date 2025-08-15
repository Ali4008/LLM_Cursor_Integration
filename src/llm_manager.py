"""
LLM model management and inference logic.

This module handles all aspects of the language model lifecycle:
- Model discovery and selection
- Loading and initialization
- Inference and response generation
"""

import os
import logging
from typing import Optional, Dict, Any
from datetime import datetime
from huggingface_hub import snapshot_download
from llama_cpp import Llama
from .config import get_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMManager:
    """Manages LLM model lifecycle and inference"""
    
    def __init__(self):
        self.config = get_config()
        self.model: Optional[Llama] = None
        self.model_info: Dict[str, Any] = {}
        
    def download_models(self) -> str:
        """
        Download models from HuggingFace to the storage directory.
        
        Returns:
            str: Success message with download details
            
        Raises:
            RuntimeError: If no valid models are found after download
        """
        model_config = self.config["model"]
        storage_path = model_config["storage_path"]
        
        os.makedirs(storage_path, exist_ok=True)
        logger.info(f"Downloading models from {model_config['repository']}...")
        
        try:
            snapshot_download(
                repo_id=model_config["repository"],
                local_dir=storage_path,
                local_dir_use_symlinks=False,
                allow_patterns=model_config["file_patterns"]
            )
            
            downloaded_files = os.listdir(storage_path)
            gguf_files = [f for f in downloaded_files if f.endswith(".gguf")]
            
            logger.info(f"Downloaded {len(gguf_files)} model files: {gguf_files}")
            
            if not gguf_files:
                raise RuntimeError("No GGUF model files found after download")
            
            return f"Successfully downloaded {len(gguf_files)} model variants"
            
        except Exception as e:
            logger.error(f"Error downloading models: {e}")
            raise
    
    def find_best_model(self) -> Optional[str]:
        """
        Find the best available model based on preference order.
        
        Returns:
            Optional[str]: Path to the best model, or None if none found
        """
        model_config = self.config["model"]
        storage_path = model_config["storage_path"]
        
        if not os.path.exists(storage_path):
            logger.warning(f"Storage directory does not exist: {storage_path}")
            return None
        
        available_files = os.listdir(storage_path)
        logger.info(f"Available files: {available_files}")
        
        # Check preferred models in order
        for preferred in model_config["preferred_variants"]:
            model_path = os.path.join(storage_path, preferred)
            if os.path.exists(model_path):
                logger.info(f"Selected preferred model: {preferred}")
                return model_path
        
        # Fallback to any GGUF file
        gguf_files = [f for f in available_files if f.endswith(".gguf")]
        if gguf_files:
            fallback_path = os.path.join(storage_path, gguf_files[0])
            logger.info(f"Using fallback model: {gguf_files[0]}")
            return fallback_path
        
        logger.warning("No GGUF model files found")
        return None
    
    def load_model(self) -> bool:
        """
        Load the LLM model for inference.
        
        Returns:
            bool: True if successful, False otherwise
        """
        if self.model is not None:
            logger.info("Model already loaded")
            return True
        
        try:
            model_path = self.find_best_model()
            if not model_path:
                logger.error("No suitable model found")
                return False
            
            logger.info(f"Loading model from: {model_path}")
            
            llm_config = self.config["llm"]
            self.model = Llama(
                model_path=model_path,
                n_ctx=llm_config["context_length"],
                n_threads=llm_config["thread_count"],
                verbose=llm_config["verbose"]
            )
            
            # Store model metadata
            self.model_info = {
                "path": model_path,
                "name": os.path.basename(model_path),
                "size": self._get_file_size(model_path),
                "loaded_at": datetime.utcnow().isoformat(),
                "config": llm_config
            }
            
            logger.info(f"Model loaded successfully: {self.model_info['name']}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def generate_response(self, prompt: str, temperature: float = None, max_tokens: int = None) -> Dict[str, Any]:
        """
        Generate a response using the loaded model.
        
        Args:
            prompt: Input text prompt
            temperature: Sampling temperature (uses config default if None)
            max_tokens: Maximum tokens to generate (uses config default if None)
            
        Returns:
            Dict containing the response and metadata
            
        Raises:
            RuntimeError: If model is not loaded
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load_model() first.")
        
        # Use config defaults if not specified
        llm_config = self.config["llm"]
        temperature = temperature or llm_config["temperature"]
        max_tokens = max_tokens or llm_config["max_tokens"]
        
        # Format prompt for better model understanding
        formatted_prompt = f"User: {prompt}\nAssistant:"
        
        try:
            logger.info(f"Generating response (temp={temperature}, max_tokens={max_tokens})")
            
            output = self.model(
                prompt=formatted_prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                stop=["User:", "\n\n"]
            )
            
            response_text = output["choices"][0]["text"].strip()
            
            return {
                "response": response_text,
                "metadata": {
                    "model": self.model_info.get("name", "unknown"),
                    "tokens_generated": len(response_text.split()),
                    "temperature": temperature,
                    "max_tokens": max_tokens
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise
    
    def is_loaded(self) -> bool:
        """Check if model is currently loaded"""
        return self.model is not None
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model"""
        return self.model_info.copy()
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get system information"""
        model_config = self.config["model"]
        storage_path = model_config["storage_path"]
        
        info = {
            "storage_path": storage_path,
            "storage_exists": os.path.exists(storage_path)
        }
        
        if os.path.exists(storage_path):
            files = os.listdir(storage_path)
            gguf_files = [f for f in files if f.endswith(".gguf")]
            info.update({
                "total_files": len(files),
                "model_files": len(gguf_files),
                "available_models": gguf_files
            })
        
        return info
    
    def _get_file_size(self, file_path: str) -> str:
        """Get human-readable file size"""
        try:
            size = os.path.getsize(file_path)
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.1f}{unit}"
                size /= 1024.0
            return f"{size:.1f}TB"
        except:
            return "unknown"

# Global manager instance
_manager = None

def get_manager() -> LLMManager:
    """Get the global LLM manager instance"""
    global _manager
    if _manager is None:
        _manager = LLMManager()
    return _manager
