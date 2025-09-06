#!/usr/bin/env python3
"""
#MODULE4:LAB 15 - Integration Testing
End-to-end system validation and real-world scenario testing.
Tests imports, tool functionality, memory management, and component integration.
"""

def test_imports():
    print("Testing imports...")
    
    try:
        from utils.config import Config
        print("✅ Config imported successfully")
        
        from utils.logger import setup_logger
        logger = setup_logger("test")
        print("✅ Logger imported and configured successfully")
        
        print("⚠️ Skipping BaseTool (requires pydantic)")
        print("⚠️ Skipping CalculatorTool (requires pydantic)")
        print("⚠️ Skipping WebSearchTool (requires pydantic)")
        from core.memory import ConversationMemory
        memory = ConversationMemory()
        print("✅ ConversationMemory imported successfully")
        
        from core.prompts import get_system_prompt
        prompt = get_system_prompt()
        print("✅ Prompts imported successfully")
        
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

async def test_calculator():
    print("\nTesting calculator...")
    
    try:
        from tools.calculator import CalculatorTool
        
        calc = CalculatorTool()
        
        result = await calc.execute("2 + 3")
        if result.success and result.data["result"] == 5:
            print("✅ Calculator: Basic addition works")
        else:
            print(f"❌ Calculator: Basic addition failed - {result}")
            return False
        
        result = await calc.execute("(10 + 5) * 2")
        if result.success and result.data["result"] == 30:
            print("✅ Calculator: Complex expression works")
        else:
            print(f"❌ Calculator: Complex expression failed - {result}")
            return False
        
        result = await calc.execute("invalid expression")
        if not result.success:
            print("✅ Calculator: Error handling works")
        else:
            print("❌ Calculator: Error handling failed")
            return False
            
        return True
    except Exception as e:
        print(f"❌ Calculator test failed: {e}")
        return False

def test_memory():
    print("\nTesting memory...")
    
    try:
        from core.memory import ConversationMemory
        
        memory = ConversationMemory()
        
        memory.add_message("user", "Hello")
        memory.add_message("assistant", "Hi there!")
        
        messages = memory.get_messages()
        if len(messages) == 2:
            print("✅ Memory: Message storage works")
        else:
            print(f"❌ Memory: Expected 2 messages, got {len(messages)}")
            return False
        
        context = memory.get_context()
        if context and "user: Hello" in context:
            print("✅ Memory: Context generation works")
        else:
            print(f"❌ Memory: Context generation failed - {context}")
            return False
        
        return True
    except Exception as e:
        print(f"❌ Memory test failed: {e}")
        return False

async def main():
    print("🧪 Running Personal Assistant Agent Core Tests\n")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 3
    
    if test_imports():
        tests_passed += 1
        
    if await test_calculator():
        tests_passed += 1
        
    if test_memory():
        tests_passed += 1
    
    print("\n" + "=" * 50)
    print(f"Tests completed: {tests_passed}/{total_tests} passed")
    
    if tests_passed == total_tests:
        print("🎉 All core functionality tests passed!")
        print("\n📝 Next steps:")
        print("1. Create a .env file with your OpenAI API key")
        print("2. Install dependencies: pip install -r requirements.txt")
        print("3. Run: python main.py")
        return True
    else:
        print("❌ Some tests failed. Check the errors above.")
        return False

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())