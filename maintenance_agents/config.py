from dataclasses import dataclass
from maintenance_agents.data_analyst import build_data_analyst_agent
from maintenance_agents.technical_expert import build_technical_expert_agent
from maintenance_agents.planner import build_planner_agent
from maintenance_agents.head_maintenance import build_head_maintenance_agent, AnalysisRequestInput
from maintenance_agents.report_generator import build_report_generator_agent
from maintenance_agents.translator import build_translator_agent
import asyncio

@dataclass
class MaintenanceAgentsBundle:
    head_maintenance: object
    planner: object
    data_analyst: object
    technical_expert: object
    report_generator: object
    translator: object


def build_maintenance_agents(session_id: str = None) -> MaintenanceAgentsBundle:
    # Build individual agents with session_id
    planner = build_planner_agent()
    data_analyst = build_data_analyst_agent(session_id=session_id)
    technical_expert = build_technical_expert_agent(session_id=session_id)
    report_generator = build_report_generator_agent(session_id=session_id)
    translator = build_translator_agent()
    
    # Build the main orchestrator with access to all specialists
    head_maintenance = build_head_maintenance_agent(
        planner, data_analyst, technical_expert, report_generator
    )
    
    return MaintenanceAgentsBundle(
        head_maintenance=head_maintenance,
        planner=planner,
        data_analyst=data_analyst,
        technical_expert=technical_expert,
        report_generator=report_generator,
        translator=translator
    )