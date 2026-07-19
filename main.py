import json
import sys

from dotenv import load_dotenv
from graph import build_graph

load_dotenv()


def run(paper_path: str):
    app = build_graph()

    initial_state = {
        "paper_path": paper_path,
        "raw_text": "",
        "methodology_text": "",
        "is_complete": False,
        "gap_notes": "",
        "retry_count": 0,
        "protocol_steps": [],
        "feasibility_report": {},
    }

    final_state = app.invoke(initial_state)

    output = {
        "protocol_steps": final_state["protocol_steps"],
        "feasibility_report": final_state["feasibility_report"],
        "gap_notes": final_state["gap_notes"],
        "retry_count": final_state["retry_count"],
        "is_complete": final_state["is_complete"],
    }

    with open("output.json", "w") as f:
        json.dump(output, f, indent=2)

    print(json.dumps(output, indent=2))
    print("\nSaved to output.json")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <path_to_paper.pdf>")
        sys.exit(1)
    run(sys.argv[1])
