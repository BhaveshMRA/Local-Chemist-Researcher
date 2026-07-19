from ollama_client import chat

MAX_RETRIES = 2


def check_completeness(methodology_text: str) -> tuple[bool, str]:
    """Ask the model whether the methodology has enough detail to run as
    a step-by-step lab protocol (real reasoning, not a stub)."""
    prompt = (
        "Review this methodology text. Is it detailed enough to follow as "
        "a step-by-step lab protocol (specific reagent amounts, "
        "temperatures, durations)? Reply with 'COMPLETE' on the first line "
        "if yes, or 'INCOMPLETE' followed by a short list of exactly "
        "what's missing.\n\n"
        f"{methodology_text}"
    )
    response = chat([{"role": "user", "content": prompt}])
    is_complete = response.strip().upper().startswith("COMPLETE")
    return is_complete, response


def gap_fill_search_stub(gap_notes: str) -> str:
    """
    STUB for Phase 1 — Phase 2 replaces this with a real Tavily search for
    the missing details in cited references or supplementary materials.
    Returns a placeholder so the retry loop can be proven end to end now.
    """
    return (
        "[STUB — Phase 2 will replace this with a real Tavily search "
        f"for the missing details]: {gap_notes}"
    )


def gap_check_node(state: dict) -> dict:
    """LangGraph node: judges completeness, tracks retry count so the
    loop can't run forever on a genuinely vague paper."""
    is_complete, notes = check_completeness(state["methodology_text"])
    state["is_complete"] = is_complete
    state["gap_notes"] = notes
    state["retry_count"] = state.get("retry_count", 0) + 1
    return state


def gap_search_node(state: dict) -> dict:
    """LangGraph node: stub search step — appends the stub result to
    raw_text so the parser has 'new' material to re-extract from."""
    stub_result = gap_fill_search_stub(state["gap_notes"])
    state["raw_text"] = state["raw_text"] + "\n\n" + stub_result
    return state
