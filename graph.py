from langgraph.graph import StateGraph, END

from state import ReflexState
from parser_agent import parser_node
from gap_search import gap_check_node, gap_search_node, MAX_RETRIES
from protocol_generator_agent import protocol_generator_node
from feasibility_checker import feasibility_checker_node


def route_after_gap_check(state: ReflexState) -> str:
    """Conditional edge: loop back through gap_search if incomplete,
    otherwise move on. retry_count cap prevents an infinite loop on a
    paper that's just genuinely too vague to complete."""
    if state["is_complete"] or state["retry_count"] >= MAX_RETRIES:
        return "protocol_generator"
    return "gap_search"


def build_graph():
    graph = StateGraph(ReflexState)

    graph.add_node("parser", parser_node)
    graph.add_node("gap_check", gap_check_node)
    graph.add_node("gap_search", gap_search_node)
    graph.add_node("protocol_generator", protocol_generator_node)
    graph.add_node("feasibility_checker", feasibility_checker_node)

    graph.set_entry_point("parser")
    graph.add_edge("parser", "gap_check")
    graph.add_conditional_edges(
        "gap_check",
        route_after_gap_check,
        {"gap_search": "gap_search", "protocol_generator": "protocol_generator"},
    )
    graph.add_edge("gap_search", "parser")
    graph.add_edge("protocol_generator", "feasibility_checker")
    graph.add_edge("feasibility_checker", END)

    return graph.compile()
