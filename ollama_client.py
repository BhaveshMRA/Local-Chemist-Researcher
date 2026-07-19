import os
import httpx

OLLAMA_BASE_URL = "https://ollama.com"
MODEL_NAME = "gemma4:31b-cloud"


def chat(messages: list[dict], temperature: float = 0.3) -> str:
    """
    Send a chat request to Ollama Cloud and return the assistant's reply text.
    Note: gemma4:31b-cloud is text-only (no vision) — that's fine here since
    Phase 1 only parses text. If Phase 3 needs figure parsing, swap in a
    vision-capable model for that specific call.
    """
    api_key = os.environ.get("OLLAMA_API_KEY")
    if not api_key:
        raise RuntimeError("OLLAMA_API_KEY not set. Add it to your .env file.")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False,
        "options": {"temperature": temperature},
    }

    # follow_redirects=True matters here — Ollama Cloud's API has redirected
    # POST requests before, and httpx does NOT follow redirects on POST by
    # default the way some other clients do.
    with httpx.Client(follow_redirects=True, timeout=120) as client:
        response = client.post(f"{OLLAMA_BASE_URL}/api/chat", headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    return data["message"]["content"]
