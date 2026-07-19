import json
import re
from ollama_client import chat


KNOWN_FORMULA_CORRECTIONS = {
    "K2SO8": "K2S2O8",
    "KMnNO4": "KMnO4",
}


def generate_protocol(methodology_text: str, source_text: str | None = None) -> list[dict]:
    """Ask the model to convert methodology text into structured steps.
    action_type is the field Phase 4's animation engine will key off of —
    keep it constrained to this list so the animation library can match
    every step to a template."""
    prompt = (
        "Convert the following methodology into a JSON array of protocol "
        "steps. Each step must have exactly these fields:\n"
        '- "step_number": integer\n'
        '- "action_type": one of ["pour","heat","stir","wait","filter","mix","cool","other"]\n'
        '- "description": short imperative instruction\n'
        '- "params": object of relevant quantities/temperatures\n'
        '- "duration_seconds": integer, 0 if not time-based\n\n'
        "CRITICAL: Reproduce every chemical formula and reagent name EXACTLY "
        "as it appears in the source text, character for character — do not "
        "rearrange digits or letters. Write all formulas as PLAIN TEXT ONLY "
        "— e.g. H2SO4 — never as LaTeX or markdown math notation "
        "(do NOT write $\\text{H}_2\\text{SO}_4$ or anything with $ signs, "
        "\\text{}, or underscores).\n\n"
        "Return ONLY the JSON array, no other text, no markdown fences.\n\n"
        f"METHODOLOGY:\n{methodology_text}"
    )
    response = chat([{"role": "user", "content": prompt}])
    steps = _parse_json_array(response)
    steps = _normalize_latex_in_steps(steps)
    steps = _apply_known_corrections(steps)
    _warn_on_formula_mismatches(steps, source_text or methodology_text)
    return steps


def _parse_json_array(text: str) -> list[dict]:
    """Models sometimes wrap JSON in ```json fences even when told not
    to — strip those before parsing so this doesn't break silently."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("```")[1]
        if cleaned.startswith("json"):
            cleaned = cleaned[4:]
    try:
        return json.loads(cleaned.strip())
    except json.JSONDecodeError as e:
        raise ValueError(f"Model did not return valid JSON:\n{text}") from e


def _normalize_latex_text(text: str) -> str:
    """Converts LaTeX math notation to plain text, e.g.
    '$\\text{K}_2\\text{SO}_8$' -> 'K2SO8'. Runs BEFORE the correction
    table and the warning check, since both need plain text to work —
    the prompt-level instruction alone wasn't reliable at preventing the
    model from generating LaTeX in the first place."""
    if not isinstance(text, str):
        return text
    text = text.replace("$", "")
    text = re.sub(r"\\text\{([^}]*)\}", r"\1", text)
    text = re.sub(r"_(\d)", r"\1", text)
    text = text.replace("\\", "")
    return text


def _normalize_latex_in_steps(steps: list[dict]) -> list[dict]:
    for step in steps:
        if isinstance(step.get("description"), str):
            step["description"] = _normalize_latex_text(step["description"])

        normalized_params = {}
        for key, value in step.get("params", {}).items():
            new_key = _normalize_latex_text(key)
            new_value = _normalize_latex_text(value) if isinstance(value, str) else value
            normalized_params[new_key] = new_value
        step["params"] = normalized_params
    return steps


def _apply_known_corrections(steps: list[dict]) -> list[dict]:
    """
    Hardcoded fix for reagent formulas gemma4:31b-cloud has consistently
    gotten wrong across repeated test runs (K2S2O8 reproducibly comes out
    as K2SO8). Runs AFTER LaTeX normalization — previously this silently
    failed to fire whenever the model LaTeX-wrapped the formula, since the
    literal substring "K2SO8" never appeared inside "$\\text{K}_2\\text{SO}_8$".
    Not a general solution — extend this dict if new mangled formulas show
    up on other test papers. Phase 3's PubChem lookup makes this obsolete.
    """
    for step in steps:
        if isinstance(step.get("description"), str):
            for wrong, right in KNOWN_FORMULA_CORRECTIONS.items():
                step["description"] = step["description"].replace(wrong, right)

        fixed_params = {}
        for key, value in step.get("params", {}).items():
            new_key = key
            for wrong, right in KNOWN_FORMULA_CORRECTIONS.items():
                new_key = new_key.replace(wrong, right)
            new_value = value
            if isinstance(value, str):
                for wrong, right in KNOWN_FORMULA_CORRECTIONS.items():
                    new_value = new_value.replace(wrong, right)
            fixed_params[new_key] = new_value
        step["params"] = fixed_params
    return steps


FORMULA_PATTERN = re.compile(r"\b[A-Z][a-z]?\d*(?:[A-Z][a-z]?\d*){1,}\b")


def _warn_on_formula_mismatches(steps: list[dict], source_text: str) -> None:
    """Best-effort sanity check, now running on LaTeX-normalized text so
    it can actually see full formula tokens instead of fragments."""
    compact_source = re.sub(r"\s+", "", source_text)

    for step in steps:
        for key, value in step.get("params", {}).items():
            candidates = [key]
            if isinstance(value, str):
                candidates.append(value)
            for text in candidates:
                for token in FORMULA_PATTERN.findall(text):
                    if token not in compact_source:
                        print(
                            f"[WARN] Step {step.get('step_number')}: '{token}' "
                            f"in params key/value '{key}' not found in source "
                            f"text — check manually."
                        )


def protocol_generator_node(state: dict) -> dict:
    """LangGraph node: turns finalized methodology into structured steps."""
    state["protocol_steps"] = generate_protocol(
        state["methodology_text"], source_text=state.get("raw_text")
    )
    return state
