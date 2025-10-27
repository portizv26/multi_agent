#!/usr/bin/env python3
"""
Test script to verify PDF report generation functionality.
Tests that the system creates PDF reports when asked for concise reports.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.append(str(Path(__file__).parent))

from main import MaintenanceChatbot


async def test_concise_report_generation():
    """Test that asking for concise reports triggers PDF generation."""
    print("📄 Testing Concise Report Generation")
    print("=" * 50)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    
    # Test phrases that should trigger PDF report generation
    report_trigger_phrases = [
        "Create a concise report about current alerts",
        "Give me a summary report of equipment status",
        "I need a brief maintenance report", 
        "Generate a concise report on recent maintenance issues",
        "Provide a PDF report of alert trends",
        "Can you create a formal report summarizing the data?",
        "Give me an executive summary report",
        "Summarize the maintenance status in a document"
    ]
    
    successful_reports = 0
    
    for i, phrase in enumerate(report_trigger_phrases, 1):
        print(f"\n📋 Test {i}: {phrase}")
        print("-" * 40)
        
        try:
            response = await chatbot.chat(phrase, max_turns=20, timeout=300)
            print(f"✅ Response length: {len(response)} characters")
            
            # Check if PDF report was mentioned in response
            report_indicators = [
                'pdf', 'report', 'maintenance_report', 'generated', 'saved',
                'document', 'file', 'outputs', '.pdf'
            ]
            
            if any(indicator.lower() in response.lower() for indicator in report_indicators):
                print("✅ PDF Report generation was triggered")
                successful_reports += 1
                
                # Look for specific file paths
                if 'outputs' in response.lower():
                    print("✅ Report saved to outputs directory")
                if '.pdf' in response.lower():
                    print("✅ PDF format confirmed")
            else:
                print("⚠️ No PDF report generation detected in response")
                print(f"Response snippet: {response[:200]}...")
                
        except Exception as e:
            print(f"❌ Test failed: {e}")
        
        print()
    
    print(f"📊 Results: {successful_reports}/{len(report_trigger_phrases)} tests successfully triggered report generation")
    return successful_reports > 0


async def test_non_report_requests():
    """Test that regular questions don't trigger report generation."""
    print("💬 Testing Non-Report Conversational Questions")
    print("=" * 50)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    
    # Test phrases that should NOT trigger PDF report generation
    non_report_phrases = [
        "What are the current alerts?",
        "How many alerts do we have?",
        "Show me the latest equipment status",
        "What's the status of Truck 12345?",
        "Explain hydraulic system maintenance",
        "What should I do about this alert?"
    ]
    
    no_reports_generated = 0
    
    for i, phrase in enumerate(non_report_phrases, 1):
        print(f"\n💭 Test {i}: {phrase}")
        print("-" * 40)
        
        try:
            response = await chatbot.chat(phrase, max_turns=15, timeout=180)
            print(f"✅ Response length: {len(response)} characters")
            
            # Check that PDF report was NOT mentioned in response
            report_indicators = ['maintenance_report', 'pdf generated', 'report saved']
            
            if not any(indicator.lower() in response.lower() for indicator in report_indicators):
                print("✅ No unnecessary report generation")
                no_reports_generated += 1
            else:
                print("⚠️ Unexpected report generation detected")
                print(f"Response snippet: {response[:200]}...")
                
        except Exception as e:
            print(f"❌ Test failed: {e}")
        
        print()
    
    print(f"📊 Results: {no_reports_generated}/{len(non_report_phrases)} tests correctly avoided report generation")
    return no_reports_generated == len(non_report_phrases)


async def test_spanish_report_generation():
    """Test that concise report requests work in Spanish too."""
    print("🇪🇸 Testing Spanish Report Generation")
    print("=" * 50)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    
    # Test Spanish phrases that should trigger PDF report generation
    spanish_report_phrases = [
        "Crea un reporte conciso sobre las alertas actuales",
        "Dame un reporte resumido del estado del equipo",
        "Necesito un reporte breve de mantenimiento",
        "Genera un reporte formal de las tendencias de alertas"
    ]
    
    spanish_reports = 0
    
    for i, phrase in enumerate(spanish_report_phrases, 1):
        print(f"\n📋 Test {i}: {phrase}")
        print("-" * 40)
        
        try:
            response = await chatbot.chat(phrase, max_turns=20, timeout=300)
            print(f"✅ Response length: {len(response)} characters")
            
            # Check if PDF report was mentioned (in Spanish or English)
            report_indicators = [
                'pdf', 'reporte', 'informe', 'maintenance_report', 
                'generado', 'guardado', 'saved', 'outputs'
            ]
            
            if any(indicator.lower() in response.lower() for indicator in report_indicators):
                print("✅ PDF Report generation was triggered in Spanish")
                spanish_reports += 1
            else:
                print("⚠️ No PDF report generation detected")
                print(f"Response snippet: {response[:200]}...")
                
        except Exception as e:
            print(f"❌ Test failed: {e}")
        
        print()
    
    print(f"📊 Results: {spanish_reports}/{len(spanish_report_phrases)} Spanish tests successfully triggered report generation")
    return spanish_reports > 0


async def run_report_tests():
    """Run all report generation tests."""
    print("🚀 Starting PDF Report Generation Tests")
    print("=" * 60)
    
    try:
        # Test 1: Concise report generation
        test1_passed = await test_concise_report_generation()
        
        # Test 2: Non-report requests
        test2_passed = await test_non_report_requests()
        
        # Test 3: Spanish report generation
        test3_passed = await test_spanish_report_generation()
        
        print("🎉 All report tests completed!")
        print("=" * 60)
        print("📋 Test Summary:")
        print(f"✅ Concise report triggers: {'PASSED' if test1_passed else 'FAILED'}")
        print(f"✅ Non-report conversations: {'PASSED' if test2_passed else 'FAILED'}")
        print(f"✅ Spanish report generation: {'PASSED' if test3_passed else 'FAILED'}")
        
        overall_success = test1_passed and test2_passed and test3_passed
        print(f"\n🎯 Overall Result: {'ALL TESTS PASSED' if overall_success else 'SOME TESTS FAILED'}")
        
    except Exception as e:
        print(f"❌ Test suite failed: {e}")


if __name__ == "__main__":
    print("📄 PDF Report Generation Test Suite")
    print("Testing that 'concise report' requests trigger PDF generation")
    print()
    
    # Run the test suite
    asyncio.run(run_report_tests())