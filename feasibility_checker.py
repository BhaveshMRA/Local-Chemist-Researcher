def feasibility_checker_node(state: dict) -> dict:
    """
    STUB for Phase 1. Phase 3 replaces this with real PubChem lookups per
    reagent, plus real confidence scoring. For now every step gets a
    placeholder tag so the output schema already matches what Phase 4's
    UI expects — nobody has to change the JSON shape later.
    """
    for step in state["protocol_steps"]:
        step["feasibility"] = "UNCHECKED — PubChem integration pending (Phase 3)"
        step["confidence"] = "UNSCORED — confidence scoring pending (Phase 3)"

    state["feasibility_report"] = {
        "status": "stub",
        "note": "Real PubChem safety checks land in Phase 3",
    }
    return state
