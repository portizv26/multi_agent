"""
Simple test to verify the chatbot is working correctly.
Run this after setup to ensure everything is configured properly.
"""

import asyncio
import os
from dotenv import load_dotenv

load_dotenv()


async def test_initialization():
    """Test that the chatbot can be initialized."""
    print("Testing chatbot initialization...")
    try:
        from main import MaintenanceChatbot
        chatbot = MaintenanceChatbot()
        await chatbot.initialize()
        print("✅ Chatbot initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        return False


async def test_session_memory():
    """Test that session memory works across turns."""
    print("\nTesting session memory...")
    try:
        from main import MaintenanceChatbot
        chatbot = MaintenanceChatbot()
        await chatbot.initialize()
        
        # First message
        await chatbot.chat("Hello, my name is Test User")
        
        # Second message - should remember context
        response = await chatbot.chat("What is my name?")
        
        # Check conversation history
        history = await chatbot.get_conversation_history()
        
        if len(history) >= 4:  # 2 user messages + 2 assistant messages
            print(f"✅ Session memory working - {len(history)} messages in history")
            return True
        else:
            print(f"❌ Session memory issue - only {len(history)} messages")
            return False
            
    except Exception as e:
        print(f"❌ Session test failed: {e}")
        return False


async def test_environment():
    """Test that environment variables are set."""
    print("\nTesting environment configuration...")
    
    checks = {
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
        "BUCKET_NAME": os.getenv("BUCKET_NAME"),
        "ACCESS_KEY": os.getenv("ACCESS_KEY"),
        "SECRET_KEY": os.getenv("SECRET_KEY")
    }
    
    all_set = True
    for key, value in checks.items():
        if value:
            # Don't print actual keys, just confirm they exist
            print(f"✅ {key} is set")
        else:
            print(f"⚠️ {key} is not set (may be optional)")
            if key == "OPENAI_API_KEY":
                all_set = False
    
    return all_set


async def test_data_manager():
    """Test that data manager is working (without actually loading from S3)."""
    print("\nTesting data manager...")
    try:
        from data_manager import DataManager
        dm = DataManager()
        paths = dm.get_local_data_paths()
        print(f"✅ Data manager initialized")
        print(f"   Local data paths: {paths}")
        return True
    except Exception as e:
        print(f"❌ Data manager test failed: {e}")
        return False


async def test_tools():
    """Test that tools can be imported."""
    print("\nTesting tools...")
    try:
        from tools import get_data_analysis_tools, get_report_generation_tools
        
        data_tools = get_data_analysis_tools()
        report_tools = get_report_generation_tools()
        
        print(f"✅ Data analysis tools: {len(data_tools)} available")
        print(f"✅ Report generation tools: {len(report_tools)} available")
        return True
    except Exception as e:
        print(f"❌ Tools test failed: {e}")
        return False


async def test_agents():
    """Test that all agents can be built."""
    print("\nTesting agent configuration...")
    try:
        from maintenance_agents.config import build_maintenance_agents
        
        bundle = build_maintenance_agents()
        
        agents = [
            ('head_maintenance', bundle.head_maintenance),
            ('planner', bundle.planner),
            ('data_analyst', bundle.data_analyst),
            ('technical_expert', bundle.technical_expert),
            ('report_generator', bundle.report_generator)
        ]
        
        for name, agent in agents:
            if agent:
                print(f"✅ {name} agent built successfully")
            else:
                print(f"❌ {name} agent is None")
                return False
        
        return True
    except Exception as e:
        print(f"❌ Agent configuration test failed: {e}")
        return False


async def run_all_tests():
    """Run all tests."""
    print("="*60)
    print("MAINTENANCE CHATBOT - SYSTEM TEST")
    print("="*60)
    
    tests = [
        ("Environment Configuration", test_environment),
        ("Data Manager", test_data_manager),
        ("Tools", test_tools),
        ("Agent Configuration", test_agents),
        ("Chatbot Initialization", test_initialization),
        ("Session Memory", test_session_memory),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test '{test_name}' crashed: {e}")
            results.append((test_name, False))
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\n{passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready to use.")
    else:
        print("\n⚠️ Some tests failed. Please check configuration and dependencies.")
    
    return passed == total


if __name__ == "__main__":
    asyncio.run(run_all_tests())