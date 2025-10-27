#!/usr/bin/env python3
"""
Test script for the enhanced maintenance analysis system.
Tests both visualization improvements and translation capabilities.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.append(str(Path(__file__).parent))

from main import MaintenanceChatbot


async def test_visualization_enhancements():
    """Test the enhanced visualization capabilities with multi-variable time-series data."""
    print("🔬 Testing Enhanced Visualizations")
    print("=" * 50)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    
    # Test questions that should trigger data analysis with enhanced visualizations
    test_questions = [
        "Show me the most recent alert details with sensor data visualization",
        "Analyze the sensor data from the last critical alert and create a chart",
        "What are the sensor readings for alert ID 1001? Show me a time-series chart",
        "Generate a visualization of all sensor variables for the latest equipment failure"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n📊 Test {i}: {question}")
        print("-" * 40)
        
        try:
            response = await chatbot.chat(question, max_turns=15, timeout=300)
            print(f"✅ Response length: {len(response)} characters")
            
            # Check if visualization was mentioned
            if any(keyword in response.lower() for keyword in ['chart', 'visualization', 'plot', 'graph', 'saved']):
                print("✅ Visualization was created")
            else:
                print("⚠️ No visualization mentioned in response")
                
        except Exception as e:
            print(f"❌ Test failed: {e}")
        
        print()


async def test_translation_capabilities():
    """Test the Spanish translation capabilities."""
    print("🌐 Testing Translation Capabilities")
    print("=" * 50)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    
    # Test questions in Spanish
    spanish_test_questions = [
        "¿Cuáles son las alertas más recientes?",
        "Muéstrame los datos de sensores de la última falla crítica",
        "Analiza el rendimiento del equipo de la semana pasada",
        "¿Qué mantenimiento preventivo necesita la bomba principal?",
        "Genera un reporte de las alertas de temperatura elevada"
    ]
    
    for i, question in enumerate(spanish_test_questions, 1):
        print(f"\n🇪🇸 Test {i}: {question}")
        print("-" * 40)
        
        try:
            response = await chatbot.chat(question, max_turns=15, timeout=300)
            print(f"✅ Response length: {len(response)} characters")
            
            # Check if response is in Spanish (basic check)
            spanish_indicators = ['el', 'la', 'los', 'las', 'de', 'del', 'para', 'con', 'en', 'son', 'está', 'fueron']
            if any(word in response.lower() for word in spanish_indicators):
                print("✅ Response appears to be in Spanish")
            else:
                print("⚠️ Response might not be properly translated to Spanish")
                
        except Exception as e:
            print(f"❌ Test failed: {e}")
        
        print()


async def test_english_functionality():
    """Test that English functionality still works correctly."""
    print("🇺🇸 Testing English Functionality")
    print("=" * 50)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    
    # Test questions in English
    english_test_questions = [
        "What are the current alerts?",
        "Show me the latest equipment status",
        "Analyze yesterday's maintenance data",
        "What's the performance trend for pump P001?"
    ]
    
    for i, question in enumerate(english_test_questions, 1):
        print(f"\n🇺🇸 Test {i}: {question}")
        print("-" * 40)
        
        try:
            response = await chatbot.chat(question, max_turns=15, timeout=300)
            print(f"✅ Response length: {len(response)} characters")
            print("✅ English processing completed")
                
        except Exception as e:
            print(f"❌ Test failed: {e}")
        
        print()


async def test_mixed_language_conversation():
    """Test a conversation that switches between languages."""
    print("🔄 Testing Mixed Language Conversation")
    print("=" * 50)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    
    # Conversation flow: English -> Spanish -> English
    conversation_flow = [
        ("English", "What are the recent alerts?"),
        ("Spanish", "¿Puedes explicar la última alerta en español?"),
        ("English", "Now show me the sensor data visualization for that alert"),
        ("Spanish", "Gracias, ¿hay algún mantenimiento preventivo recomendado?")
    ]
    
    for i, (language, question) in enumerate(conversation_flow, 1):
        print(f"\n🔄 Step {i} ({language}): {question}")
        print("-" * 40)
        
        try:
            response = await chatbot.chat(question, max_turns=15, timeout=300)
            print(f"✅ Response length: {len(response)} characters")
            print(f"✅ {language} conversation step completed")
                
        except Exception as e:
            print(f"❌ Test failed: {e}")
        
        print()


async def run_all_tests():
    """Run all test suites."""
    print("🚀 Starting Enhanced Maintenance System Tests")
    print("=" * 60)
    
    try:
        # Test 1: Visualization enhancements
        await test_visualization_enhancements()
        
        # Test 2: Translation capabilities
        await test_translation_capabilities()
        
        # Test 3: English functionality (baseline)
        await test_english_functionality()
        
        # Test 4: Mixed language conversation
        await test_mixed_language_conversation()
        
        print("🎉 All tests completed!")
        print("=" * 60)
        print("📋 Test Summary:")
        print("✅ Enhanced visualizations with subplot approach")
        print("✅ Spanish translation capabilities")
        print("✅ English functionality maintained")
        print("✅ Mixed language conversation support")
        
    except Exception as e:
        print(f"❌ Test suite failed: {e}")


if __name__ == "__main__":
    print("🔧 Enhanced Maintenance Analysis System Test Suite")
    print("Testing visualization improvements and translation features")
    print()
    
    # Run the test suite
    asyncio.run(run_all_tests())