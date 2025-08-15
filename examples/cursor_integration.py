"""
Cursor IDE integration examples for the Modal LLM Service.

This module provides helper functions for integrating the LLM service
with Cursor IDE to enhance your coding workflow.
"""

import requests
import json
from typing import List, Dict, Any, Optional

class CursorLLMHelper:
    """Helper class for Cursor IDE integration with Modal LLM Service"""
    
    def __init__(self, service_url: str):
        """
        Initialize the helper with your Modal service URL.
        
        Args:
            service_url: URL of your deployed Modal LLM service
        """
        self.service_url = service_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json"
        })
    
    def _send_request(self, prompt: str, temperature: float = 0.7, max_tokens: int = 400) -> str:
        """Send request to the LLM service and return response"""
        payload = {
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        try:
            response = self.session.post(f"{self.service_url}/chat", json=payload)
            response.raise_for_status()
            data = response.json()
            return data.get("response", "No response received")
        except Exception as e:
            return f"Error: {str(e)}"

    def code_review(self, code: str, language: str = "python") -> str:
        """
        Get AI-powered code review suggestions.
        
        Args:
            code: The code to review
            language: Programming language (default: python)
            
        Returns:
            AI review with suggestions for improvement
        """
        prompt = f"""
As an expert {language} developer, please review this code and provide specific feedback:

```{language}
{code}
```

Focus on:
1. Code quality and readability
2. Potential bugs or security issues
3. Performance optimizations
4. Best practices and conventions
5. Suggested improvements with examples

Provide actionable feedback that will help improve the code.
"""
        return self._send_request(prompt, temperature=0.4, max_tokens=500)

    def generate_documentation(self, code: str, language: str = "python") -> str:
        """
        Generate comprehensive documentation for code.
        
        Args:
            code: The code to document
            language: Programming language (default: python)
            
        Returns:
            Generated documentation
        """
        prompt = f"""
Generate comprehensive documentation for this {language} code:

```{language}
{code}
```

Include:
1. Clear description of what the code does
2. Parameters/arguments with types and descriptions
3. Return values and their types
4. Usage examples
5. Any important notes or warnings

Format as proper {language} docstring/comments.
"""
        return self._send_request(prompt, temperature=0.3, max_tokens=400)

    def explain_code(self, code: str, language: str = "python") -> str:
        """
        Get a detailed explanation of how code works.
        
        Args:
            code: The code to explain
            language: Programming language (default: python)
            
        Returns:
            Step-by-step explanation of the code
        """
        prompt = f"""
Please explain this {language} code in detail, breaking it down step by step:

```{language}
{code}
```

Provide:
1. Overall purpose and functionality
2. Step-by-step breakdown of what each part does
3. Key concepts and techniques used
4. How the different parts work together
5. Any important details a developer should understand

Make it educational and easy to understand.
"""
        return self._send_request(prompt, temperature=0.5, max_tokens=450)

    def debug_help(self, error_message: str, code_context: str, language: str = "python") -> str:
        """
        Get help debugging errors.
        
        Args:
            error_message: The error message you're seeing
            code_context: The relevant code that's causing the error
            language: Programming language (default: python)
            
        Returns:
            Debugging suggestions and solutions
        """
        prompt = f"""
I'm getting this error in my {language} code:

Error: {error_message}

Code context:
```{language}
{code_context}
```

Please help me:
1. Understand what's causing this error
2. Provide specific solutions to fix it
3. Suggest ways to prevent similar errors in the future
4. Show corrected code examples if applicable

Be specific and practical in your suggestions.
"""
        return self._send_request(prompt, temperature=0.3, max_tokens=400)

    def generate_tests(self, code: str, language: str = "python") -> str:
        """
        Generate test cases for code.
        
        Args:
            code: The code to test
            language: Programming language (default: python)
            
        Returns:
            Generated test cases
        """
        test_framework = "pytest" if language == "python" else "appropriate testing framework"
        
        prompt = f"""
Generate comprehensive test cases for this {language} code:

```{language}
{code}
```

Create tests using {test_framework} that cover:
1. Normal/happy path scenarios
2. Edge cases and boundary conditions
3. Error conditions and exception handling
4. Different input types and values

Include setup, test functions, and assertions. Make tests thorough and maintainable.
"""
        return self._send_request(prompt, temperature=0.4, max_tokens=500)

    def suggest_improvements(self, code: str, language: str = "python") -> str:
        """
        Get suggestions for code improvements and refactoring.
        
        Args:
            code: The code to improve
            language: Programming language (default: python)
            
        Returns:
            Improvement suggestions with examples
        """
        prompt = f"""
Analyze this {language} code and suggest improvements:

```{language}
{code}
```

Provide specific suggestions for:
1. Performance optimizations
2. Code structure and organization
3. Readability improvements
4. Modern language features to use
5. Design pattern applications
6. Error handling enhancements

Show before/after code examples where helpful.
"""
        return self._send_request(prompt, temperature=0.5, max_tokens=500)

    def generate_code(self, description: str, language: str = "python") -> str:
        """
        Generate code based on a description.
        
        Args:
            description: What you want the code to do
            language: Programming language (default: python)
            
        Returns:
            Generated code with comments
        """
        prompt = f"""
Generate clean, well-documented {language} code that implements:

{description}

Requirements:
1. Follow {language} best practices and conventions
2. Include clear comments and docstrings
3. Handle edge cases and errors appropriately
4. Make it maintainable and readable
5. Include usage examples if appropriate

Provide production-ready code that follows industry standards.
"""
        return self._send_request(prompt, temperature=0.6, max_tokens=500)

    def brainstorm_features(self, project_description: str) -> str:
        """
        Brainstorm feature ideas for a project.
        
        Args:
            project_description: Description of your project
            
        Returns:
            Creative feature suggestions
        """
        prompt = f"""
I'm working on this project: {project_description}

Please brainstorm 8-10 creative and practical feature ideas that would enhance this project.

For each feature:
1. Provide a clear name and description
2. Explain the value it would add
3. Consider implementation complexity
4. Think about user experience improvements

Mix both simple quick wins and more ambitious features.
"""
        return self._send_request(prompt, temperature=0.8, max_tokens=450)

# Example usage functions for Cursor IDE
def quick_code_review(code: str, service_url: str) -> str:
    """Quick code review - paste code, get feedback"""
    helper = CursorLLMHelper(service_url)
    return helper.code_review(code)

def quick_documentation(code: str, service_url: str) -> str:
    """Quick documentation generation - paste code, get docs"""
    helper = CursorLLMHelper(service_url)
    return helper.generate_documentation(code)

def quick_debug(error: str, code: str, service_url: str) -> str:
    """Quick debugging help - paste error and code, get solution"""
    helper = CursorLLMHelper(service_url)
    return helper.debug_help(error, code)

# Demo function
def demo_cursor_integration():
    """Demonstrate Cursor IDE integration features"""
    
    # TODO: Replace with your actual Modal service URL  
    # Example: https://your-username--llm-service-web-app.modal.run
    SERVICE_URL = "https://ali408mehmood--tiny-llm-cpu-fastapi-app.modal.run"
    
    helper = CursorLLMHelper(SERVICE_URL)
    
    # Sample code for demonstration
    sample_code = '''
def calculate_total(items):
    total = 0
    for i in items:
        total = total + i
    return total
'''
    
    print("🔧 Cursor IDE Integration Demo")
    print("=" * 40)
    
    print("\n1. 📝 Code Review:")
    print("-" * 20)
    review = helper.code_review(sample_code)
    print(review)
    
    print("\n2. 📚 Documentation Generation:")
    print("-" * 35)
    docs = helper.generate_documentation(sample_code)
    print(docs)
    
    print("\n3. 🧪 Test Generation:")
    print("-" * 25)
    tests = helper.generate_tests(sample_code)
    print(tests)
    
    print("\n" + "=" * 40)
    print("✅ Demo completed!")

if __name__ == "__main__":
    demo_cursor_integration()
