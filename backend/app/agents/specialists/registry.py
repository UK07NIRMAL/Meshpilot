from app.agents.specialists.base import SpecialistAgent
from app.agents.specialists.devops import DevOpsAgent
from app.agents.specialists.finance import FinanceAgent
from app.agents.specialists.marketing import MarketingAgent
from app.agents.specialists.report import ReportAgent
from app.agents.specialists.research import ResearchAgent
from app.agents.specialists.sales import SalesAgent
from app.core.exceptions import AgentExecutionError
from app.models.agent import AgentType

_REGISTRY: dict[AgentType, SpecialistAgent] = {
    AgentType.RESEARCH: ResearchAgent(),
    AgentType.MARKETING: MarketingAgent(),
    AgentType.SALES: SalesAgent(),
    AgentType.FINANCE: FinanceAgent(),
    AgentType.REPORT: ReportAgent(),
    AgentType.DEVOPS: DevOpsAgent(),
}


def get_specialist(agent_type: str | AgentType) -> SpecialistAgent:
    if isinstance(agent_type, str):
        try:
            agent_type = AgentType(agent_type)
        except ValueError as exc:
            raise AgentExecutionError(f"Unknown agent type: {agent_type!r}") from exc

    specialist = _REGISTRY.get(agent_type)
    if specialist is None:
        raise AgentExecutionError(f"No specialist registered for agent type: {agent_type}")
    return specialist
