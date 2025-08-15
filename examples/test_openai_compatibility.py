"""
Test script for OpenAI API compatibility.

This script verifies that the deployed LLM service is compatible with OpenAI's API format,
which is required for Cursor IDE integration.
"""

import requests
import json
from typing import Dict, Any

class OpenAICompatibilityTester:
    """Test OpenAI API compatibility for Cursor IDE integration"""
    
    def __init__(self, base_url: str):
        """
        Initialize the tester with the service URL.
        
        Args:
            base_url: The base URL of your deployed Modal service
        """
        self.base_url = base_url.rstrip('/')
        
    def test_models_endpoint(self) -> Dict[str, Any]:
        """Test the /v1/models endpoint"""
        print("🔍 Testing /v1/models endpoint...")
        
        try:
            response = requests.get(f"{self.base_url}/v1/models")
            response.raise_for_status()
            
            data = response.json()
            print(f"✅ Models endpoint working!")
            print(f"📋 Available models: {[model['id'] for model in data['data']]}")
            
            return {"success": True, "data": data}
            
        except Exception as e:
            print(f"❌ Models endpoint failed: {e}")
            return {"success": False, "error": str(e)}
    
    def test_chat_completions(self, model: str = "qwen2.5-0.5b-instruct") -> Dict[str, Any]:
        """Test the /v1/chat/completions endpoint"""
        print(f"💬 Testing /v1/chat/completions with model: {model}...")
        
        payload = {
            "model": model,
            "messages": [
                {"role": "user", "content": "Write a simple Python function to add two numbers"}
            ],
            "temperature": 0.7,
            "max_tokens": 150
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/v1/chat/completions",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            
            data = response.json()
            
            # Verify OpenAI format structure
            required_fields = ["id", "object", "created", "model", "choices", "usage"]
            for field in required_fields:
                if field not in data:
                    raise ValueError(f"Missing required field: {field}")
            
            print(f"✅ Chat completions working!")
            print(f"📝 Response: {data['choices'][0]['message']['content'][:100]}...")
            print(f"📊 Tokens used: {data['usage']['total_tokens']}")
            
            return {"success": True, "data": data}
            
        except Exception as e:
            print(f"❌ Chat completions failed: {e}")
            return {"success": False, "error": str(e)}
    
    def test_cursor_scenario(self) -> Dict[str, Any]:
        """Test a typical Cursor IDE usage scenario"""
        print("🎯 Testing Cursor IDE scenario...")
        
        # Simulate a code completion request that Cursor might make
        payload = {
            "model": "qwen2.5-0.5b-instruct",
            "messages": [
                {"role": "system", "content": "You are a helpful coding assistant."},
                {"role": "user", "content": "Complete this Python function:\n\ndef fibonacci(n):\n    # TODO: implement fibonacci sequence"}
            ],
            "temperature": 0.3,
            "max_tokens": 200
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/v1/chat/completions",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            
            data = response.json()
            generated_code = data['choices'][0]['message']['content']
            
            print(f"✅ Cursor scenario working!")
            print(f"🔧 Generated code:\n{generated_code}")
            
            return {"success": True, "data": data}
            
        except Exception as e:
            print(f"❌ Cursor scenario failed: {e}")
            return {"success": False, "error": str(e)}
    
    def run_full_test(self) -> bool:
        """Run comprehensive compatibility tests"""
        print("🚀 Starting OpenAI Compatibility Tests")
        print("=" * 60)
        
        # Test 1: Models endpoint
        models_result = self.test_models_endpoint()
        if not models_result["success"]:
            return False
        
        print()
        
        # Test 2: Chat completions
        chat_result = self.test_chat_completions()
        if not chat_result["success"]:
            return False
        
        print()
        
        # Test 3: Cursor scenario
        cursor_result = self.test_cursor_scenario()
        if not cursor_result["success"]:
            return False
        
        print()
        print("🎉 All tests passed! Your service is OpenAI-compatible and ready for Cursor IDE.")
        print()
        print("📋 Next steps for Cursor integration:")
        print(f"1. Open Cursor IDE settings")
        print(f"2. Set 'Override OpenAI Base URL' to: {self.base_url}/v1")
        print(f"3. Set 'OpenAI API Key' to any dummy value (e.g., 'dummy-key')")
        print(f"4. Select 'qwen2.5-0.5b-instruct' as your model")
        print(f"5. Start coding with your custom AI assistant!")
        
        return True

def main():
    """Main test function"""
    # TODO: Update this URL with your actual deployed Modal service URL
    SERVICE_URL = "https://ali408mehmood--llm-service-web-app.modal.run"
    
    print("🤖 OpenAI Compatibility Test for Cursor IDE Integration")
    print("=" * 60)
    print(f"🔗 Testing service: {SERVICE_URL}")
    print()
    
    tester = OpenAICompatibilityTester(SERVICE_URL)
    
    # Run comprehensive tests
    success = tester.run_full_test()
    
    if success:
        print("\n🏆 SUCCESS: Your LLM service is ready for Cursor IDE integration!")
    else:
        print("\n❌ FAILED: Please check the errors above and redeploy your service.")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())



