from agents import Agent, ModelSettings
from utils import load_prompt, DISCLAIMER
from tools import get_data_analysis_tools


def build_data_analyst_agent():
    data_tools = get_data_analysis_tools()
    
    return Agent(
        name="Data Analyst Agent",
        instructions=(
            load_prompt("data_analyst_base.md") + DISCLAIMER
        ),
        model="gpt-4.1",
        tools=data_tools,
        model_settings=ModelSettings(temperature=0.1)
    )