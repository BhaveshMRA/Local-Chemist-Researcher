# Reflux — Phase 1 (Working Model)

Core LangGraph pipeline: PDF in, structured JSON protocol out. No UI, no
sponsor tools yet — feasibility and gap-search are stubs by design (see
build plan for what lands in Phase 2/3).

## Setup

1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add your real `OLLAMA_API_KEY`
   (get one at ollama.com — this is a different key from a local Ollama
   install, it's specifically for Cloud API access)
3. Run: `python main.py path/to/paper.pdf`

Output prints to console and saves to `output.json`.

## What each file does

- `state.py` — the shared state schema every node reads/writes
- `ollama_client.py` — the one function that talks to gemma4:31b-cloud
- `parser_agent.py` — PDF text extraction + methodology isolation
- `gap_search.py` — completeness check (real) + gap-fill search (stub)
- `protocol_generator_agent.py` — methodology text → structured step JSON
- `feasibility_checker.py` — stub, sets up the schema Phase 3 will fill in
- `graph.py` — wires all nodes into the LangGraph pipeline with the retry loop
- `main.py` — entry point, run this

## Known Phase 1 limits (intentional, not bugs)

- Gap-fill search is a stub — it won't actually find missing details yet
- Feasibility/confidence fields are placeholders on every step
- No figure/schematic parsing — gemma4:31b-cloud is text-only anyway
- Truncates paper text to 12k chars per call — fine for testing, raise
  later since the model supports up to 256k tokens
