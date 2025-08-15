"""
Example client for the Modal LLM Service.

This script demonstrates how to interact with the deployed LLM service,
including health checks and chat completions.
"""

import requests
import json
import time
from typing import List, Dict, Any

class LLMClient:
    """Client for interacting with the Modal LLM Service"""
    
    def __init__(self, base_url: str):
        """
        Initialize the client with the service URL.
        
        Args:
            base_url: The URL of your deployed Modal service
        """
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        
        # Set headers for JSON communication
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json"
        })
    
    def health_check(self) -> Dict[str, Any]:
        """
        Check the health status of the service.
        
        Returns:
            Dict containing health information
        """
        try:
            response = self.session.get(f"{self.base_url}/health")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": f"Health check failed: {str(e)}"}
    
    def load_model(self) -> Dict[str, Any]:
        """
        Manually trigger model loading.
        
        Returns:
            Dict containing load result
        """
        try:
            response = self.session.post(f"{self.base_url}/load_model")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": f"Model loading failed: {str(e)}"}
    
    def chat(self, message: str, temperature: float = 0.7, max_tokens: int = 256) -> Dict[str, Any]:
        """
        Send a chat message and get an AI response.
        
        Args:
            message: The user's message
            temperature: Creativity level (0.0 to 2.0)
            max_tokens: Maximum response length
            
        Returns:
            Dict containing the AI response or error
        """
        payload = {
            "messages": [{"role": "user", "content": message}],
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        try:
            response = self.session.post(f"{self.base_url}/chat", json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": f"Chat request failed: {str(e)}"}
    
    def chat_conversation(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        """
        Send a multi-turn conversation to the service.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            **kwargs: Additional parameters for the chat request
            
        Returns:
            Dict containing the AI response or error
        """
        payload = {
            "messages": messages,
            **kwargs
        }
        
        try:
            response = self.session.post(f"{self.base_url}/chat", json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": f"Conversation request failed: {str(e)}"}

def demo():
    """Demonstration of the LLM service client"""
    
    # TODO: Replace with your actual Modal service URL
    # Example: https://your-username--llm-service-web-app.modal.run
    SERVICE_URL = "https://ali408mehmood--llm-service-web-app-dev.modal.run"
    
    print("🤖 Modal LLM Service - Client Demo")
    print("=" * 50)
    
    # Create client
    client = LLMClient(SERVICE_URL)
    
    # 1. Health Check
    print("\n1. 🏥 Health Check")
    print("-" * 20)
    health = client.health_check()
    print(json.dumps(health, indent=2))
    
    if health.get("status") != "healthy":
        print("\n⚠️  Service is not healthy. Attempting to load model...")
        load_result = client.load_model()
        print(json.dumps(load_result, indent=2))
        
        # Wait a moment for model to load
        print("Waiting for model to load...")
        time.sleep(5)
    
    # 2. Simple Chat
    print("\n2. 💬 Simple Chat")
    print("-" * 20)
    response = client.chat("Explain artificial intelligence in simple terms.")
    if "error" in response:
        print(f"❌ Error: {response['error']}")
    else:
        print(f"🤖 AI Response: {response['response']}")
        if response.get("metadata"):
            print(f"📊 Metadata: {response['metadata']}")
    
    # 3. Creative Writing (Higher Temperature)
    print("\n3. 🎨 Creative Writing")
    print("-" * 25)
    response = client.chat(
        "Write a short poem about coding.",
        temperature=0.9,
        max_tokens=150
    )
    if "error" in response:
        print(f"❌ Error: {response['error']}")
    else:
        print(f"🎭 Creative Response: {response['response']}")
    
    # 4. Technical Question (Lower Temperature)
    print("\n4. 🔧 Technical Question")
    print("-" * 25)
    response = client.chat(
        "What are the main principles of REST API design?",
        temperature=0.3,
        max_tokens=300
    )
    if "error" in response:
        print(f"❌ Error: {response['error']}")
    else:
        print(f"🎯 Technical Response: {response['response']}")
    
    # 5. Multi-turn Conversation
    print("\n5. 🗣️  Multi-turn Conversation")
    print("-" * 30)
    conversation = [
        {"role": "user", "content": "What is machine learning?"},
        {"role": "assistant", "content": "Machine learning is a subset of AI that enables computers to learn from data."},
        {"role": "user", "content": "Can you give me a practical example?"}
    ]
    
    response = client.chat_conversation(conversation, temperature=0.7, max_tokens=200)
    if "error" in response:
        print(f"❌ Error: {response['error']}")
    else:
        print(f"🤖 Conversation Response: {response['response']}")
    
    print("\n" + "=" * 50)
    print("✅ Demo completed! Your LLM service is working correctly.")
    print(f"🔗 Service URL: {SERVICE_URL}")

if __name__ == "__main__":
    demo()
