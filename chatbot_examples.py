"""
Examples demonstrating different usage patterns for the Maintenance Chatbot.

This file shows how to use the chatbot in various scenarios:
1. Single question-answer
2. Multi-turn conversation with context
3. Embedding in a custom application
4. Handling different request types
"""

import asyncio
from main import MaintenanceChatbot


async def example_1_single_question():
    """Example 1: Simple single question and answer."""
    print("\n" + "="*60)
    print("EXAMPLE 1: Single Question")
    print("="*60)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    await chatbot.load_data()
    
    response = await chatbot.chat("How many total alerts do we have?")
    print(f"\nResponse: {response}")


async def example_2_conversation_flow():
    """Example 2: Multi-turn conversation with context."""
    print("\n" + "="*60)
    print("EXAMPLE 2: Conversation Flow")
    print("="*60)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    await chatbot.load_data()
    
    # Turn 1: Initial question
    await chatbot.chat("What are the most common alert types in our fleet?")
    
    # Turn 2: Follow-up using context
    await chatbot.chat("Can you create a visualization of that?")
    
    # Turn 3: Drill down
    await chatbot.chat("Which trucks have the most alerts?")
    
    # Turn 4: Specific action
    await chatbot.chat("What should we do about the truck with the most alerts?")
    
    # Show conversation history
    history = await chatbot.get_conversation_history()
    print(f"\n📋 Total conversation messages: {len(history)}")


async def example_3_different_request_types():
    """Example 3: Different types of requests."""
    print("\n" + "="*60)
    print("EXAMPLE 3: Different Request Types")
    print("="*60)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    await chatbot.load_data()
    
    # Quick fact-based question
    print("\n--- Quick Question ---")
    await chatbot.chat("How many alerts are severity level high?")
    
    # Data analysis request
    print("\n--- Analysis Request ---")
    await chatbot.chat("Analyze the pattern of hydraulic system alerts over the past week")
    
    # Visualization request
    print("\n--- Visualization Request ---")
    await chatbot.chat("Show me a chart comparing alert frequencies by equipment type")
    
    # Comprehensive report request
    print("\n--- Report Request ---")
    await chatbot.chat("Generate a comprehensive maintenance report for the executive team")


async def example_4_correction_and_refinement():
    """Example 4: Handling corrections and refinements."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Corrections and Refinements")
    print("="*60)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    await chatbot.load_data()
    
    # Initial request
    await chatbot.chat("Show me alert statistics for all trucks")
    
    # Refine the request
    await chatbot.chat("Actually, just show me trucks with more than 20 alerts")
    
    # Further refinement
    await chatbot.chat("And only hydraulic-related alerts")
    
    # Ask for action items
    await chatbot.chat("Based on this analysis, what are the top 3 actions we should take?")


async def example_5_embedded_application():
    """Example 5: Embedding in a custom application."""
    print("\n" + "="*60)
    print("EXAMPLE 5: Embedded Application Pattern")
    print("="*60)
    
    # Simulate a custom application with user loop
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    
    # In a real app, you might load data on-demand
    data_loaded = await chatbot.load_data()
    
    if not data_loaded:
        print("⚠️ Data not available - running in limited mode")
    
    # Simulate user interactions (in real app, these would come from user input)
    user_inputs = [
        "Hello, I need help analyzing our maintenance data",
        "What are the critical alerts right now?",
        "Thanks, can you create a summary report?",
    ]
    
    for i, user_input in enumerate(user_inputs, 1):
        print(f"\n--- Turn {i} ---")
        response = await chatbot.chat(user_input, max_turns=15)
        
        # In a real app, you would return this response to the user interface
        # For example: return JsonResponse({'response': response})
    
    # Example: Getting recent conversation for UI display
    recent = await chatbot.get_conversation_history(limit=4)
    print(f"\n📱 Recent conversation (for UI): {len(recent)} messages")


async def example_6_session_management():
    """Example 6: Managing conversation sessions."""
    print("\n" + "="*60)
    print("EXAMPLE 6: Session Management")
    print("="*60)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    await chatbot.load_data()
    
    # First conversation
    print("\n--- First Conversation ---")
    await chatbot.chat("What's the status of Truck 101?")
    await chatbot.chat("And Truck 102?")
    
    history_before = await chatbot.get_conversation_history()
    print(f"Messages before clear: {len(history_before)}")
    
    # Clear conversation to start fresh
    print("\n--- Clearing Conversation ---")
    await chatbot.clear_conversation()
    
    # New conversation - no memory of previous
    print("\n--- New Conversation ---")
    await chatbot.chat("What's the average number of alerts per truck?")
    
    history_after = await chatbot.get_conversation_history()
    print(f"Messages after clear: {len(history_after)}")


async def example_7_error_handling():
    """Example 7: Handling various error scenarios."""
    print("\n" + "="*60)
    print("EXAMPLE 7: Error Handling")
    print("="*60)
    
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    
    # Try without loading data first (graceful degradation)
    print("\n--- Without Data Loaded ---")
    response = await chatbot.chat("Tell me about maintenance best practices for mining trucks")
    
    # With timeout handling
    print("\n--- With Short Timeout ---")
    response = await chatbot.chat(
        "Perform comprehensive analysis of all systems",
        timeout=5  # Very short timeout for demo
    )
    
    # Now load data and try again
    print("\n--- After Loading Data ---")
    await chatbot.load_data()
    response = await chatbot.chat("What's the total alert count?")


async def main():
    """Run all examples."""
    print("\n🔧 MAINTENANCE CHATBOT USAGE EXAMPLES\n")
    
    # Choose which example to run:
    
    # await example_1_single_question()
    # await example_2_conversation_flow()
    # await example_3_different_request_types()
    # await example_4_correction_and_refinement()
    await example_5_embedded_application()
    # await example_6_session_management()
    # await example_7_error_handling()
    
    print("\n✅ Examples completed!")


if __name__ == "__main__":
    asyncio.run(main())