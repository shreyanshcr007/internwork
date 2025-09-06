import requests
import json
import os
import sys

# Add the project root to the path to import config
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

try:
    from config import CURSOR_API_KEY, CURSOR_API_URL, CURSOR_MODEL
except ImportError:
    print("Warning: Could not import config. Using fallback values.")
    CURSOR_API_KEY = "key_23282846e565bc4636deba7458a79245a3c5a8395c63b8fcc21caa430cedf666"
    CURSOR_API_URL = "https://api.cursor.com"
    CURSOR_MODEL = "gpt-4"

# Mock request data for testing
requests_storage = {
    'REQ-20250904-2F1B49B5': {
        'project_title': 'boot file',
        'sre_task': 'vrl-script',
        'system_type': 'linux',
        'change_type': 'core-logic',
        'prompt_input': 'send request to api',
        'context_prompt': 'Test context prompt'
    }
}

async def generate_cursor_response(request_id: str, user_answer: str) -> str:
    """Generate Cursor AI response using real AI API"""
    if request_id not in requests_storage:
        return "I understand your request. How can I help you further?"
    print(1)

    request_data = requests_storage[request_id]
    sre_task = request_data.get('sre_task', 'VRL Script')
    system_type = request_data.get('system_type', 'Linux')
    project_title = request_data.get('project_title', 'Project')
    context_prompt = request_data.get('context_prompt', '')
    

    try:
        
        print(f"Using Cursor API Key: {CURSOR_API_KEY}...")
        print(f"Using Cursor API URL: {CURSOR_API_URL}")
        print(f"Using Model: {CURSOR_MODEL}")
        
        # Create the prompt for the AI
        ai_prompt = f"""
You are an expert SRE engineer helping with a {sre_task} project called '{project_title}' for {system_type} systems.

Project Context:
{context_prompt}

User's Question/Request: {user_answer}

Please provide a detailed, technical response that:
1. Directly addresses the user's request
2. Provides specific, actionable guidance
3. Considers the {system_type} environment and {sre_task} requirements
4. Includes relevant technical details and best practices
5. Is conversational but professional

Respond as if you're an experienced SRE engineer helping a colleague.
"""
        
        # Call the Cursor API directly
        headers = {
            "Authorization": f"Bearer {CURSOR_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": CURSOR_MODEL,
            "messages": [
                {"role": "system", "content": "You are an expert SRE engineer with deep knowledge of infrastructure, monitoring, automation, and best practices."},
                {"role": "user", "content": ai_prompt}
            ],
            "max_tokens": 1000,
            "temperature": 0.7
        }
        print("pratyush")  
        print(f"Making API call to: {CURSOR_API_URL}/v1/chat/completions")
        print(f"Using API key: {CURSOR_API_KEY}...")
        
        # Try Cursor's chat completions endpoint first
        response = requests.post(
            f"{CURSOR_API_URL}/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        # If that fails, try Cursor's agent endpoint with a valid repository
        if response.status_code != 200:
            print(f"Chat completions failed, trying agent endpoint...")
            agent_payload = {
                "prompt": {
                    "text": ai_prompt
                },
                "source": {
                    "repository": "https://github.com/microsoft/vscode",
                    "ref": "main"
                }
            }
            response = requests.post(
                f"{CURSOR_API_URL}/v0/agents",
                headers=headers,
                json=agent_payload,
                timeout=30
            )
        
        print(f"API Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            print(f"Cursor API error: {response.status_code} - {response.text}")
            # Don't raise exception, return fallback response instead
            return f"I understand your request about '{user_answer}'. For your {sre_task} project on {system_type}, I can help with code generation, architecture explanations, optimization, testing, and monitoring setup. What specific aspect would you like me to focus on?"
        
    except Exception as e:
        print(f"Error calling AI API: {e}")
        # Fallback to contextual response
        return f"I understand your request about '{user_answer}'. For your {sre_task} project on {system_type}, I can help with code generation, architecture explanations, optimization, testing, and monitoring setup. What specific aspect would you like me to focus on?"

def generate_context_prompt(request_data: dict) -> str:
    """Generate context-rich prompt for Cursor"""
    project_title = request_data.get('project_title', 'Project')
    sre_task = request_data.get('sre_task', 'VRL Script')
    system_type = request_data.get('system_type', 'Linux')
    change_type = request_data.get('change_type', 'Core Logic')
    prompt_input = request_data.get('prompt_input', '')
    
    context_prompt = f"""
# SRE AI Nexus Request Context

## Project Information
- **Project Title**: {project_title}
- **SRE Task**: {sre_task}
- **System Type**: {system_type}
- **Change Type**: {change_type}

## User Requirements
{prompt_input}

## Technical Specifications
- Target System: {system_type.lower()}-based infrastructure
- Implementation Type: {change_type.lower()}
- SRE Best Practices: Observability, reliability, maintainability
- Production-ready code with proper error handling and logging

## Cursor Rules & Context
- Follow SRE principles and best practices
- Implement comprehensive error handling
- Include proper logging and monitoring
- Ensure code is production-ready
- Add appropriate documentation
- Consider scalability and performance
"""
    return context_prompt

async def save_request_to_file(request_data: dict):
    """Save request data to a JSON file"""
    try:
        # Create requests directory if it doesn't exist
        requests_dir = "requests"
        os.makedirs(requests_dir, exist_ok=True)
        
        # Save to file
        filename = f"{request_data['id']}.json"
        filepath = os.path.join(requests_dir, filename)
        
        with open(filepath, 'w') as f:
            json.dump(request_data, f, indent=2)
        
        print(f"Request saved to file: {filepath}")
        
    except Exception as e:
        print(f"Error saving request to file: {e}")

# Test the function
import asyncio

async def test_cursor_response():
    result = await generate_cursor_response('REQ-20250904-2F1B49B5', 'send request to api')
    print("Result:", result)
    return result

# Run the test
if __name__ == "__main__":
    asyncio.run(test_cursor_response())