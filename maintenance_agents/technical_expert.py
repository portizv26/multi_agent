from agents import Agent, ModelSettings
from utils import load_prompt, DISCLAIMER

MODEL_TECHNICAL_EXPERT = "gpt-4o-mini"

def build_technical_expert_agent():
    return Agent(
        name="Technical Expert Agent",
        instructions=(
            load_prompt("technical_expert_base.md") + DISCLAIMER
        ),
        model=MODEL_TECHNICAL_EXPERT,
        tools=[],
        model_settings=ModelSettings(temperature=0.2)
    )