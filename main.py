import datetime
import json
import os
import re
from pathlib import Path
from agents import Runner, add_trace_processor, trace, OpenAIConversationsSession
from agents.tracing.processors import BatchTraceProcessor
from utils import FileSpanExporter, output_file
from maintenance_agents.config import build_maintenance_agents
from data_manager import DataManager
import asyncio
from dotenv import load_dotenv
load_dotenv()

add_trace_processor(BatchTraceProcessor(FileSpanExporter()))


def is_english(text: str) -> bool:
    """
    Simple heuristic to detect if text is likely in English.
    Returns True if text appears to be English, False otherwise.
    """
    # Common English words that rarely appear in Spanish
    english_indicators = [
        'the', 'and', 'are', 'you', 'for', 'any', 'can', 'have', 'this', 'with',
        'from', 'they', 'been', 'said', 'each', 'which', 'their', 'what', 'will',
        'about', 'if', 'up', 'out', 'time', 'there', 'year', 'so', 'think'
    ]
    
    # Spanish words that rarely appear in English
    spanish_indicators = [
        'el', 'la', 'de', 'que', 'y', 'es', 'en', 'un', 'se', 'no', 'te', 'lo',
        'le', 'da', 'su', 'por', 'son', 'con', 'para', 'al', 'del', 'está',
        'pero', 'sus', 'las', 'una', 'como', 'qué', 'sí', 'cómo', 'dónde'
    ]
    
    # Convert to lowercase and split into words
    words = re.findall(r'\b\w+\b', text.lower())
    
    # Count indicators
    english_count = sum(1 for word in words if word in english_indicators)
    spanish_count = sum(1 for word in words if word in spanish_indicators)
    
    # If we have strong indicators, use them
    if english_count > 0 and spanish_count == 0:
        return True
    elif spanish_count > 0 and english_count == 0:
        return False
    
    # Fallback: check for common English patterns
    english_patterns = [
        r'\bwhat\s+(is|are)\b',
        r'\bhow\s+(to|can|do)\b', 
        r'\bshow\s+me\b',
        r'\bcan\s+you\b',
        r'\bi\s+(need|want|have)\b'
    ]
    
    spanish_patterns = [
        r'\b¿.*\?\b',
        r'\bqué\s+(es|son)\b',
        r'\bcómo\s+\w+\b',
        r'\bmuéstrame\b',
        r'\bpuedes\b',
        r'\bnecesito\b'
    ]
    
    for pattern in english_patterns:
        if re.search(pattern, text.lower()):
            return True
            
    for pattern in spanish_patterns:
        if re.search(pattern, text.lower()):
            return False
    
    # Default to English if uncertain (conservative approach)
    return True


class MaintenanceChatbot:
    """
    Maintenance analysis chatbot with session memory.
    Handles both conversational interactions and comprehensive report generation.
    """
    
    def __init__(self, session_id: str = None):
        self.session = OpenAIConversationsSession()
        self.session_id = session_id or self.session._session_id
        self.data_manager = DataManager()
        self.bundle = None
        self.data_loaded = False
        
        # Create session-specific output directory
        self.session_output_dir = Path("outputs") / self.session_id
        self.session_output_dir.mkdir(parents=True, exist_ok=True)
        print(f"📁 Session output directory: {self.session_output_dir}")
        
    async def initialize(self):
        """Initialize the chatbot and load data."""
        if "OPENAI_API_KEY" not in os.environ:
            raise EnvironmentError("OPENAI_API_KEY not set — set it as an environment variable before running.")
        
        # Build agent bundle with session_id
        self.bundle = build_maintenance_agents(session_id=self.session_id)
        print("✅ Maintenance agents initialized")
        
    async def load_data(self, force_reload=False):
        """Load data from S3 if not already loaded."""
        if self.data_loaded and not force_reload:
            print("📊 Using previously loaded data")
            return True
            
        print("📊 Pulling latest data from S3...")
        try:
            alerts_df, alerts_details_df = await self.data_manager.pull_latest_data()
            print(f"✅ Data loaded successfully: {len(alerts_df)} alerts, {len(alerts_details_df)} detail records")
            self.data_loaded = True
            return True
        except Exception as e:
            print(f"❌ Failed to load data from S3: {e}")
            return False
    
    async def chat(self, user_message: str, max_turns: int = 30, timeout: int = 600):
        """
        Process a user message and return the agent's response with translation support.
        
        Args:
            user_message: The user's question or request
            max_turns: Maximum number of agent turns
            timeout: Timeout in seconds
            
        Returns:
            The agent's response as a string
        """
        if not self.bundle:
            await self.initialize()
        
        print(f"\n💬 User: {user_message}")
        
        with trace(
            "Maintenance Chat Turn",
            metadata={"user_message": user_message[:512]}
        ) as workflow_trace:
            try:
                # Step 1: Check if translation is needed using simple language detection
                if is_english(user_message):
                    # Message is already in English, skip translation
                    processing_message = user_message
                    original_language = "english"
                    print(f"🌐 Detected language: English (no translation needed)")
                else:
                    # Message appears to be non-English, use translator for detection and translation
                    print(f"🌐 Non-English text detected, calling translator...")
                    translated_input_response = await asyncio.wait_for(
                        Runner.run(
                            self.bundle.translator,
                            f"detect_and_translate_to_english: {user_message}",
                            session=self.session,
                            max_turns=5
                        ),
                        timeout=30
                    )
                    
                    # Extract the English text and detected language
                    translation_result = translated_input_response.final_output if hasattr(translated_input_response, 'final_output') else str(translated_input_response)
                    
                    # Parse the translation result to get English text and original language
                    if "Original language:" in translation_result and "English text:" in translation_result:
                        lines = translation_result.split('\n')
                        original_language = None
                        english_text = None
                        
                        for line in lines:
                            if line.startswith("Original language:"):
                                original_language = line.replace("Original language:", "").strip()
                            elif line.startswith("English text:"):
                                english_text = line.replace("English text:", "").strip()
                        
                        # Use English text for processing
                        processing_message = english_text if english_text else user_message
                        print(f"🌐 Detected language: {original_language}")
                        if original_language and original_language.lower() != 'english':
                            print(f"🔄 Translated to English: {processing_message}")
                    else:
                        # Fallback if translation parsing fails
                        processing_message = user_message
                        original_language = "english"
                
                # Step 2: Process with Head Maintenance
                response = await asyncio.wait_for(
                    Runner.run(
                        self.bundle.head_maintenance, 
                        processing_message, 
                        session=self.session,
                        max_turns=max_turns
                    ),
                    timeout=timeout
                )
                
                agent_response = response.final_output if hasattr(response, 'final_output') else str(response)
                
                # Step 3: Translate response back to original language if needed
                if original_language and original_language.lower() != 'english':
                    translate_back_response = await asyncio.wait_for(
                        Runner.run(
                            self.bundle.translator,
                            f"translate_to_target_language: {agent_response} | target_language: {original_language}",
                            session=self.session,
                            max_turns=3
                        ),
                        timeout=30
                    )
                    
                    final_response = translate_back_response.final_output if hasattr(translate_back_response, 'final_output') else str(translate_back_response)
                    
                    # Extract translated text
                    if "Translated text:" in final_response:
                        for line in final_response.split('\n'):
                            if line.startswith("Translated text:"):
                                final_response = line.replace("Translated text:", "").strip()
                                break
                    
                    print(f"🔄 Translated back to {original_language}: {final_response[:200]}{'...' if len(final_response) > 200 else ''}")
                else:
                    final_response = agent_response
                
                print(f"🤖 Assistant: {final_response[:200]}{'...' if len(final_response) > 200 else ''}")
                
                return final_response
                
            except asyncio.TimeoutError:
                error_msg = f"⏱️ Request timed out after {timeout} seconds."
                print(error_msg)
                return error_msg
            except Exception as e:
                error_msg = f"❌ Error processing request: {str(e)}"
                print(error_msg)
                return error_msg
    
    async def get_conversation_history(self, limit: int = None):
        """
        Get conversation history.
        
        Args:
            limit: Number of recent messages to retrieve (None for all)
            
        Returns:
            List of conversation messages
        """
        return await self.session.get_items(limit=limit)
    
    async def clear_conversation(self):
        """Clear the conversation history and start fresh."""
        self.session = OpenAIConversationsSession()
        print("🗑️ Conversation history cleared")


async def run_interactive_demo():
    """Run an interactive demo of the maintenance chatbot."""
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    
    # Load data once at startup
    data_loaded = await chatbot.load_data()
    if not data_loaded:
        print("⚠️ Continuing without data - limited functionality available")
    
    print("\n" + "="*60)
    print("🔧 MAINTENANCE ANALYSIS CHATBOT")
    print("="*60)
    print("\nThis chatbot maintains conversation context across turns.")
    print("You can ask follow-up questions, request clarifications,")
    print("or ask for comprehensive reports.\n")
    
    # Example conversation flow
    conversations = [
        f"Provide a summary of the last maintenance alert occured in our mining truck fleet. Include any relevant details and recommendations.",
        "Can you create a visualization of the elements of this alert?",
        "Use different color schemes to highlight critical issues.",
        "What are your top 3 maintenance recommendations based on this data?",
        "Summarize your findings in a concise report.",
    ]
    
    for user_msg in conversations:
        response = await chatbot.chat(user_msg)
        print(response)
        await asyncio.sleep(1)  # Brief pause between turns
    
    # Show conversation history
    print("\n" + "="*60)
    print("📋 CONVERSATION SUMMARY")
    print("="*60)
    history = await chatbot.get_conversation_history(limit=6)
    print(f"Total messages in conversation: {len(await chatbot.get_conversation_history())}")
    print(f"\nShowing last {len(history)} messages:")
    for i, msg in enumerate(history, 1):
        role = msg.get("role", "unknown")
        content = msg.get("content", "")
        if isinstance(content, list):
            # Handle complex content structure
            content = str(content)[:100]
        print(f"  {i}. {role}: {content[:80]}{'...' if len(str(content)) > 80 else ''}")


async def run_single_interaction():
    """Run a single maintenance analysis interaction."""
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    await chatbot.load_data()
    
    today_str = datetime.date.today().strftime("%B %d, %Y")
    question = (
        # f"Today is {today_str}. "
        "Provide a summary of the last maintenance alert occured in our mining truck fleet."
        " Include any relevant details and recommendations."
    )
    
    response = await chatbot.chat(question)
    return response


if __name__ == "__main__":
    # Choose which mode to run:
    # asyncio.run(run_interactive_demo())  # For multi-turn conversation demo
    asyncio.run(run_single_interaction())  # For single question mode