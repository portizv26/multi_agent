from agents import Agent, ModelSettings, function_tool, Runner
from utils import load_prompt, DISCLAIMER
from dataclasses import dataclass
from pydantic import BaseModel
import json
import asyncio


# Agent icons for output visibility
AGENT_ICONS = {
    'planner': '📋',
    'data_analyst': '📊',
    'technical_expert': '🔧',
    'report_generator': '📄',
    'head_maintenance': '👷'
}

MODEL_HEAD_MAINTENANCE = "gpt-4.1"

class AnalysisRequestInput(BaseModel):
    section: str  # e.g., 'planner', 'data_analyst', 'technical_expert', 'report_generator'
    user_question: str
    guidance: str
    context: str = ""  # Additional context like data paths or findings


# Core async functions for each specialist
async def specialist_analysis_func(agent, input: AnalysisRequestInput, agent_name: str = None):
    """Run specialist agent and print its output."""
    icon = AGENT_ICONS.get(input.section, '🤖')
    agent_label = agent_name or input.section.replace('_', ' ').title()
    
    print(f"\n{icon} {agent_label} Agent Starting...")
    print(f"   Task: {input.guidance[:100]}{'...' if len(input.guidance) > 100 else ''}")
    
    result = await Runner.run(
        starting_agent=agent,
        input=json.dumps(input.model_dump()),
        max_turns=75,
    )
    
    output = result.final_output
    print(f"\n{icon} {agent_label} Agent Response:")
    print(f"   {output[:300]}{'...' if len(output) > 300 else ''}\n")
    
    return output


async def run_analysis_specialists_parallel(
    data_analyst, technical_expert,
    data_analyst_input: AnalysisRequestInput,
    technical_expert_input: AnalysisRequestInput
):
    """Run data analyst and technical expert in parallel"""
    print("\n🔄 Running parallel analysis (Data Analyst + Technical Expert)...")
    
    results = await asyncio.gather(
        specialist_analysis_func(data_analyst, data_analyst_input, "Data Analyst"),
        specialist_analysis_func(technical_expert, technical_expert_input, "Technical Expert")
    )
    return {
        "data_analysis": results[0],
        "technical_analysis": results[1]
    }


def build_head_maintenance_agent(planner, data_analyst, technical_expert, report_generator):
    def make_agent_tool(agent, name, description, agent_name=None):
        @function_tool(name_override=name, description_override=description)
        async def agent_tool(input: AnalysisRequestInput):
            return await specialist_analysis_func(agent, input, agent_name)
        return agent_tool

    # Individual agent tools
    planner_tool = make_agent_tool(planner, "create_analysis_plan", "Create a comprehensive analysis plan based on the user question.", "Planner")
    data_analyst_tool = make_agent_tool(data_analyst, "data_analysis", "Perform data analysis on alerts data, create visualizations, and identify patterns.", "Data Analyst")
    technical_expert_tool = make_agent_tool(technical_expert, "technical_analysis", "Provide technical expertise on equipment condition and maintenance implications.", "Technical Expert")
    report_generator_tool = make_agent_tool(report_generator, "generate_report", "Generate a comprehensive maintenance report in PDF format.", "Report Generator")

    @function_tool(name_override="run_parallel_analysis", description_override="Run data analyst and technical expert analyses in parallel and return their results as a dict.")
    async def run_parallel_analysis_tool(data_analyst_input: AnalysisRequestInput, technical_expert_input: AnalysisRequestInput):
        return await run_analysis_specialists_parallel(
            data_analyst, technical_expert,
            data_analyst_input, technical_expert_input
        )

    return Agent(
        name="Head of Maintenance Agent",
        instructions=(
            load_prompt("head_maintenance_base.md") + DISCLAIMER
        ),
        model=MODEL_HEAD_MAINTENANCE,
        tools=[
            planner_tool, 
            data_analyst_tool, 
            technical_expert_tool, 
            report_generator_tool,
            run_parallel_analysis_tool
        ],
        model_settings=ModelSettings(parallel_tool_calls=True, tool_choice="auto", temperature=0)
    )