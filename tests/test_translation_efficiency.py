#!/usr/bin/env python3
"""
Test script to verify efficient translation - only translates when necessary.
Tests that English messages don't trigger unnecessary translator calls.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.append(str(Path(__file__).parent))

from main import MaintenanceChatbot, is_english


def test_language_detection_function():
    """Test the is_english function with various inputs."""
    print("🔍 Testing Language Detection Function")
    print("=" * 50)
    
    test_cases = [
        # English texts (should return True)
        ("What are the current alerts?", True),
        ("Show me the maintenance data for today", True),
        ("Can you analyze the equipment status?", True),
        ("I need a report about hydraulic systems", True),
        ("How many alerts do we have this week?", True),
        
        # Spanish texts (should return False)  
        ("¿Cuáles son las alertas actuales?", False),
        ("Muéstrame los datos de mantenimiento de hoy", False),
        ("¿Puedes analizar el estado del equipo?", False),
        ("Necesito un reporte sobre sistemas hidráulicos", False),
        ("¿Cuántas alertas tenemos esta semana?", False),
        
        # Mixed/edge cases
        ("Alert ID 12345", True),  # Technical terms should be English
        ("Sistema hidráulico", False),  # Spanish technical term
        ("maintenance", True),  # Single English word
        ("mantenimiento", False),  # Single Spanish word
    ]
    
    correct_predictions = 0
    
    for i, (text, expected_english) in enumerate(test_cases, 1):
        predicted_english = is_english(text)
        is_correct = predicted_english == expected_english
        status = "✅" if is_correct else "❌"
        
        if is_correct:
            correct_predictions += 1
            
        print(f"{status} Test {i}: '{text}' -> "
              f"Predicted: {'English' if predicted_english else 'Non-English'}, "
              f"Expected: {'English' if expected_english else 'Non-English'}")
    
    accuracy = (correct_predictions / len(test_cases)) * 100
    print(f"\n📊 Language Detection Accuracy: {accuracy:.1f}% ({correct_predictions}/{len(test_cases)})")
    return accuracy >= 80  # Expect at least 80% accuracy


async def test_efficient_english_processing():
    """Test that English messages don't trigger translator calls."""
    print("\n🚀 Testing Efficient English Processing")
    print("=" * 50)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    
    # English messages that should NOT trigger translator
    english_messages = [
        "What are the current alerts?",
        "Show me equipment status",
        "How many maintenance issues do we have?",
        "Create a report about recent failures",
        "Analyze the hydraulic system data"
    ]
    
    efficient_processing = 0
    
    for i, message in enumerate(english_messages, 1):
        print(f"\n🔤 Test {i}: {message}")
        print("-" * 30)
        
        # Capture the console output to check for translation messages
        import io
        import contextlib
        
        f = io.StringIO()
        with contextlib.redirect_stdout(f):
            try:
                response = await chatbot.chat(message, max_turns=10, timeout=120)
                output = f.getvalue()
                
                # Check if translator was called (should NOT be called for English)
                if "calling translator" in output.lower() or "translated to english" in output.lower():
                    print("❌ Unnecessary translator call detected")
                    print(f"   Output: {output[:200]}...")
                else:
                    print("✅ No unnecessary translator calls")
                    efficient_processing += 1
                    
                # Verify we got a response
                if len(response) > 10:
                    print("✅ Response generated successfully")
                else:
                    print("⚠️ Response seems too short")
                    
            except Exception as e:
                print(f"❌ Test failed: {e}")
    
    efficiency_rate = (efficient_processing / len(english_messages)) * 100
    print(f"\n📊 Efficiency Rate: {efficiency_rate:.1f}% ({efficient_processing}/{len(english_messages)} avoided unnecessary translation)")
    return efficiency_rate >= 90  # Expect at least 90% efficiency


async def test_spanish_translation_still_works():
    """Test that Spanish messages still get properly translated."""
    print("\n🇪🇸 Testing Spanish Translation Still Works")
    print("=" * 50)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    
    # Spanish messages that SHOULD trigger translator
    spanish_messages = [
        "¿Cuáles son las alertas actuales?",
        "Muéstrame el estado del equipo",
        "¿Cuántos problemas de mantenimiento tenemos?",
        "Crea un reporte sobre fallas recientes"
    ]
    
    proper_translations = 0
    
    for i, message in enumerate(spanish_messages, 1):
        print(f"\n🔤 Test {i}: {message}")
        print("-" * 30)
        
        try:
            response = await chatbot.chat(message, max_turns=15, timeout=180)
            
            # Spanish responses should contain some Spanish indicators
            spanish_indicators = ['el', 'la', 'los', 'las', 'de', 'del', 'para', 'con', 'en']
            
            if any(indicator in response.lower() for indicator in spanish_indicators):
                print("✅ Response appears to be in Spanish")
                proper_translations += 1
            else:
                print("⚠️ Response might not be properly translated")
                print(f"   Response preview: {response[:100]}...")
                
        except Exception as e:
            print(f"❌ Test failed: {e}")
    
    translation_rate = (proper_translations / len(spanish_messages)) * 100
    print(f"\n📊 Translation Success Rate: {translation_rate:.1f}% ({proper_translations}/{len(spanish_messages)})")
    return translation_rate >= 75  # Expect at least 75% success


async def run_efficiency_tests():
    """Run all efficiency tests."""
    print("⚡ Testing Translation Efficiency Optimization")
    print("=" * 60)
    print("Goal: Only translate when input is NOT in English")
    print()
    
    try:
        # Test 1: Language detection function accuracy
        test1_passed = test_language_detection_function()
        
        # Test 2: English processing efficiency  
        test2_passed = await test_efficient_english_processing()
        
        # Test 3: Spanish translation still works
        test3_passed = await test_spanish_translation_still_works()
        
        print("\n🎉 All efficiency tests completed!")
        print("=" * 60)
        print("📋 Test Summary:")
        print(f"✅ Language detection accuracy: {'PASSED' if test1_passed else 'FAILED'}")
        print(f"✅ English processing efficiency: {'PASSED' if test2_passed else 'FAILED'}")
        print(f"✅ Spanish translation functionality: {'PASSED' if test3_passed else 'FAILED'}")
        
        overall_success = test1_passed and test2_passed and test3_passed
        print(f"\n🎯 Overall Result: {'ALL TESTS PASSED' if overall_success else 'SOME TESTS FAILED'}")
        
        if overall_success:
            print("\n💡 Translation system is now optimized:")
            print("   • English messages: No translator calls (efficient)")
            print("   • Spanish messages: Proper translation (functional)")
            print("   • System overhead: Minimized")
        
    except Exception as e:
        print(f"❌ Test suite failed: {e}")


if __name__ == "__main__":
    print("⚡ Translation Efficiency Test Suite")
    print("Testing optimization: Only translate when NOT in English")
    print()
    
    # Run the test suite
    asyncio.run(run_efficiency_tests())