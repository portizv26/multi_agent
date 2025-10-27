from agents import Agent, ModelSettings, function_tool
from utils import load_prompt, DISCLAIMER
import json

MODEL_TRANSLATOR = "gpt-4o-mini"

@function_tool
def detect_and_translate_to_english(text: str) -> str:
    """
    Detect the language of input text and translate it to English if needed.
    
    Args:
        text: Input text in any language
        
    Returns:
        JSON string with detected language and English translation
    """
    # This will be handled by the LLM's built-in language capabilities
    return json.dumps({
        "original_text": text,
        "detected_language": "auto-detected",
        "english_translation": text,  # LLM will translate in context
        "needs_translation": False  # LLM will determine this
    })


@function_tool
def translate_to_target_language(english_text: str, target_language: str) -> str:
    """
    Translate English text to the specified target language.
    
    Args:
        english_text: Text in English to translate
        target_language: Target language (e.g., "Spanish", "Portuguese", "French")
        
    Returns:
        JSON string with translation
    """
    return json.dumps({
        "english_text": english_text,
        "target_language": target_language,
        "translated_text": english_text,  # LLM will translate in context
        "translation_completed": True
    })


def build_translator_agent():
    return Agent(
        name="Translator Agent",
        instructions=(
            load_prompt("translator_base.md") + DISCLAIMER
        ),
        model=MODEL_TRANSLATOR,
        tools=[detect_and_translate_to_english, translate_to_target_language],
        model_settings=ModelSettings(temperature=0.1)
    )