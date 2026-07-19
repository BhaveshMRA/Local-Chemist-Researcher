import pdfplumber
from ollama_client import chat


def extract_raw_text(pdf_path: str) -> str:
    """Pull all text out of the PDF, page by page."""
    text_chunks = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_chunks.append(page_text)
    return "\n".join(text_chunks)


def extract_methodology(raw_text: str) -> str:
    """Ask the model to isolate just the methodology/methods section."""
    prompt = (
        "You are reading a scientific paper. Extract ONLY the methodology "
        "or methods section, including any reagent lists, quantities, "
        "temperatures, and timing. If there is no clearly labeled methods "
        "section, extract the closest equivalent (experimental procedure, "
        "synthesis, protocol).\n\n"
        f"PAPER TEXT:\n{raw_text[:12000]}"
    )
    return chat([{"role": "user", "content": prompt}])


def parser_node(state: dict) -> dict:
    """LangGraph node: reads the PDF once, then re-extracts methodology
    each time this node runs (it runs again after a gap-fill loop)."""
    if not state.get("raw_text"):
        state["raw_text"] = extract_raw_text(state["paper_path"])
    state["methodology_text"] = extract_methodology(state["raw_text"])
    return state
