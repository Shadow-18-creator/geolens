from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
import operator


class AgentState(TypedDict):
    user_query: str
    company_id: Optional[int]
    event_id: Optional[str]
    intent: str
    context: dict
    draft_report: Optional[str]
    final_output: Optional[dict]
    errors: list[str]
    token_budget_remaining: int


def classify_intent(state: AgentState) -> AgentState:
    """Route user request to appropriate agent pipeline."""
    query = state["user_query"].lower()
    if any(w in query for w in ["report", "filing", "10-k", "10-q"]):
        intent = "report"
    elif any(w in query for w in ["event", "geopolitical", "news", "impact"]):
        intent = "event_impact"
    elif any(w in query for w in ["forecast", "prediction", "price"]):
        intent = "forecast"
    else:
        intent = "fact_lookup"
    return {**state, "intent": intent}


def route_agents(state: AgentState) -> str:
    return state["intent"]


def news_node(state: AgentState) -> AgentState:
    # TODO: call NewsAgent
    return {**state, "context": {**state["context"], "news": []}}


def filings_node(state: AgentState) -> AgentState:
    # TODO: call FilingsAgent
    return {**state, "context": {**state["context"], "filings": []}}


def fundamentals_node(state: AgentState) -> AgentState:
    # TODO: call FundamentalsAgent
    return {**state, "context": {**state["context"], "fundamentals": {}}}


def exposure_node(state: AgentState) -> AgentState:
    # TODO: call ExposureAgent
    return {**state, "context": {**state["context"], "exposures": []}}


def synthesis_node(state: AgentState) -> AgentState:
    # TODO: call SynthesisAgent with LLM
    draft = f"[Synthesis placeholder for query: {state['user_query']}]\n\n*Not investment advice.*"
    return {**state, "draft_report": draft}


def critic_node(state: AgentState) -> AgentState:
    # TODO: call CriticAgent
    return {
        **state,
        "final_output": {
            "report": state["draft_report"],
            "critic_passed": True,
            "citation_coverage": 0.0,
        },
    }


def build_orchestrator_graph() -> StateGraph:
    workflow = StateGraph(AgentState)
    workflow.add_node("classify_intent", classify_intent)
    workflow.add_node("news_node", news_node)
    workflow.add_node("filings_node", filings_node)
    workflow.add_node("fundamentals_node", fundamentals_node)
    workflow.add_node("exposure_node", exposure_node)
    workflow.add_node("synthesis_node", synthesis_node)
    workflow.add_node("critic_node", critic_node)

    workflow.set_entry_point("classify_intent")
    workflow.add_edge("classify_intent", "filings_node")
    workflow.add_edge("classify_intent", "fundamentals_node")
    workflow.add_edge("filings_node", "synthesis_node")
    workflow.add_edge("fundamentals_node", "synthesis_node")
    workflow.add_edge("synthesis_node", "critic_node")
    workflow.add_edge("critic_node", END)

    return workflow.compile()


orchestrator = build_orchestrator_graph()
