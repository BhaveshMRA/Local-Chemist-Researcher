from typing import TypedDict, List, Dict, Any


class ReflexState(TypedDict):
    """
    Shared state passed between every node in the graph.
    IMPORTANT: LangGraph silently drops any key not declared here when it
    hops between nodes — if a node sets a key that's missing from this
    TypedDict, it just vanishes on the next hop. Always add new keys here
    first before using them in a node.
    """
    paper_path: str
    raw_text: str
    methodology_text: str
    is_complete: bool
    gap_notes: str
    retry_count: int
    protocol_steps: List[Dict[str, Any]]
    feasibility_report: Dict[str, Any]
