#!/usr/bin/env python3
"""
Test script for P4-Cursor integration
"""

import asyncio
import sys
import os

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

try:
    from config import P4_SERVER, P4_USER, P4CLIENT, CURSOR_API_KEY, CURSOR_API_URL
    from src.frontend.main import generate_cursor_response_with_p4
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
        "Generate P4 commands to submit my code changes",
        "Create a monitoring script and show me the P4 workflow"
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

