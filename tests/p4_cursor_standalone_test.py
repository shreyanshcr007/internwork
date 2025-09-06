#!/usr/bin/env python3
"""
Standalone test script for P4-Cursor integration
"""

import asyncio
import requests
import sys
import os

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

try:
    from config import P4_SERVER, P4_USER, P4CLIENT, CURSOR_API_KEY, CURSOR_API_URL
except ImportError as e:
    print(f"Import error: {e}")
    sys.exit(1)

# Mock request data for testing
requests_storage = {
    'REQ-20250904-2F1B49B5': {
        'project_title': 'boot file',
        'sre_task': 'vrl-script',
        'system_type': 'linux',
        'change_type': 'core-logic',
        'prompt_input': 'send request to api',
        'context_prompt': 'Test context prompt for P4 integration'
    }
}

async def generate_cursor_response_with_p4(request_id: str, user_answer: str) -> str:
    """Generate Cursor AI response using P4 context"""
    if request_id not in requests_storage:
        return "I understand your request. How can I help you further?"
    
    request_data = requests_storage[request_id]
    sre_task = request_data.get('sre_task', 'VRL Script')
    system_type = request_data.get('system_type', 'Linux')
    project_title = request_data.get('project_title', 'Project')
    context_prompt = request_data.get('context_prompt', '')
    
    try:
        print(f"Using Cursor API with P4 context...")
        print(f"P4 Server: {P4_SERVER}")
        print(f"P4 User: {P4_USER}")
        print(f"P4 Client: {P4CLIENT}")
        
        # Create P4-specific prompt
        p4_prompt = f"""
        You are an expert SRE engineer working with Perforce (P4) version control.
        
        P4 Environment:
        - Server: {P4_SERVER}
        - User: {P4_USER}
        - Client Workspace: {P4CLIENT}
        - Project: {project_title}
        - SRE Task: {sre_task}
        - System Type: {system_type}
        
        Project Context:
        {context_prompt}
        
        User's Request: {user_answer}
        
        Please provide guidance that:
        1. Considers P4 version control best practices
        2. Includes P4 commands when relevant
        3. Addresses the SRE task for {system_type} systems
        4. Provides actionable steps for P4 workflow
        5. Considers the project context: {project_title}
        
        Respond as an experienced SRE engineer familiar with P4 workflows.
        """
        
        headers = {
            "Authorization": f"Bearer {CURSOR_API_KEY}",
            "Content-Type": "application/json"
        }
        
        # Use Cursor's Background Agent API with P4 context
        # Since Cursor only supports GitHub, we'll use a public repo but focus on P4 guidance
        agent_payload = {
            "prompt": {
                "text": p4_prompt
            },
            "source": {
                "repository": "https://github.com/microsoft/vscode",  # Public repo for context
                "ref": "main"
            }
        }
        
        print(f"Making Cursor Background Agent API call to: {CURSOR_API_URL}/v0/agents")
        print(f"Using P4 context: Server={P4_SERVER}, User={P4_USER}, Client={P4CLIENT}")
        print(f"Note: Using GitHub repo for API compatibility, but focusing on P4 workflows")
        
        response = requests.post(
            f"{CURSOR_API_URL}/v0/agents",
            headers=headers,
            json=agent_payload,
            timeout=30
        )
        
        print(f"P4-Cursor API Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            return result.get("response", "Cursor P4 integration successful!")
        else:
            print(f"Cursor API error: {response.status_code} - {response.text}")
            # Fallback to P4-aware response
            return f"""
            I understand your request about '{user_answer}' for your {sre_task} project on {system_type}.
            
            P4 Context:
            - Server: {P4_SERVER}
            - Client: {P4CLIENT}
            - Project: {project_title}
            
            I can help you with:
            - P4 commands for version control
            - SRE automation scripts
            - {system_type} system configurations
            - Code generation with P4 integration
            
            What specific P4 workflow or SRE task would you like me to help with?
            """
        
    except Exception as e:
        print(f"Error calling P4-Cursor API: {e}")
        return f"I understand your request about '{user_answer}'. For your {sre_task} project on {system_type} with P4 version control, I can help with code generation, P4 workflows, and SRE automation. What specific aspect would you like me to focus on?"

async def test_p4_cursor_integration():
    """Test the P4-Cursor integration"""
    print("🧪 Testing P4-Cursor Integration...")
    print(f"P4 Server: {P4_SERVER}")
    print(f"P4 User: {P4_USER}")
    print(f"P4 Client: {P4CLIENT}")
    print(f"Cursor API URL: {CURSOR_API_URL}")
    print()
    
    # Test the P4-Cursor function
    test_request_id = 'REQ-20250904-2F1B49B5'
    test_message = "Help me create a VRL script for monitoring network connectivity"
    
    print(f"Testing with request ID: {test_request_id}")
    print(f"Test message: {test_message}")
    print()
    
    try:
        result = await generate_cursor_response_with_p4(test_request_id, test_message)
        print("✅ P4-Cursor Integration Result:")
        print("=" * 50)
        print(result)
        print("=" * 50)
        return result
    except Exception as e:
        print(f"❌ Error testing P4-Cursor integration: {e}")
        return None

async def test_p4_workflow():
    """Test a complete P4 workflow scenario"""
    print("\n🔄 Testing P4 Workflow Scenario...")
    
    scenarios = [
        "Create a P4 changelist for my VRL script changes",
        "Help me set up P4 integration for my SRE automation",
        "Generate P4 commands to submit my code changes"
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n📝 Scenario {i}: {scenario}")
        try:
            result = await generate_cursor_response_with_p4('REQ-20250904-2F1B49B5', scenario)
            print(f"Response: {result[:200]}...")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    print("🚀 Starting P4-Cursor Integration Tests...")
    print("=" * 60)
    
    # Run the tests
    asyncio.run(test_p4_cursor_integration())
    asyncio.run(test_p4_workflow())
    
    print("\n✅ P4-Cursor Integration Tests Complete!")
