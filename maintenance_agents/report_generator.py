from agents import Agent, ModelSettings
from utils import load_prompt, DISCLAIMER
from tools import get_report_generation_tools

MODEL_REPORT_GENERATOR = "gpt-4.1"

def build_report_generator_agent(session_id: str = None):
    report_tools = get_report_generation_tools(session_id=session_id)
    
    return Agent(
        name="Report Generator Agent", 
        instructions=(
            load_prompt("report_generator_base.md") + DISCLAIMER
        ),
        model=MODEL_REPORT_GENERATOR,
        tools=report_tools,
        model_settings=ModelSettings(temperature=0)
    )