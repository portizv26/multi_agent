from agents import Agent, ModelSettings
from utils import load_prompt, DISCLAIMER
from tools import get_report_generation_tools


def build_report_generator_agent():
    report_tools = get_report_generation_tools()
    
    return Agent(
        name="Report Generator Agent", 
        instructions=(
            load_prompt("report_generator_base.md") + DISCLAIMER
        ),
        model="gpt-4.1",
        tools=report_tools,
        model_settings=ModelSettings(temperature=0)
    )