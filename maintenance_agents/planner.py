from agents import Agent, ModelSettings
from utils import load_prompt, DISCLAIMER

MODEL_PLANNER = "gpt-4o-mini"

def build_planner_agent():
    return Agent(
        name="Maintenance Planner Agent",
        instructions=(
            load_prompt("planner_base.md") + DISCLAIMER
        ),
        model=MODEL_PLANNER,
        tools=[],
        model_settings=ModelSettings(temperature=0.1)
    )