from agents import Agent, ModelSettings
from utils import load_prompt, DISCLAIMER


def build_technical_expert_agent():
    return Agent(
        name="Technical Expert Agent",
        instructions=(
            load_prompt("technical_expert_base.md") + DISCLAIMER
        ),
        model="gpt-4.1",
        tools=[],
        model_settings=ModelSettings(temperature=0.2)
    )