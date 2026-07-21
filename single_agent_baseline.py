import json
import time
from datetime import datetime
from agents import ask_agent
from case_studies import CASE_STUDIES

OUTPUT_FILE = "baseline_results.json"
DELAY = 10

def run_baseline():
    print("=" * 60)
    print("SINGLE AGENT BASELINE — CONTROL CONDITION")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    baseline_results = []

    for case in CASE_STUDIES:
        print(f"\nCase {case['id']}: {case['company']}")

        prompt = f"""COMPANY: {case['company']} ({case['year']})
DECISION: {case['title']}

CONTEXT:
{case['context']}

INFORMATION AVAILABLE:
{case['information_snapshot']}

OPTIONS:
{case['options']}

CONSTRAINTS:
{case['constraints']}

ETHICAL AND POLITICAL CONTEXT:
{case['ethical_political_layer']}

IMPORTANT: Reason only from the information above.
Do not use knowledge of events after {case['year']}.

Provide: your recommended option, your reasoning,
the biggest risk, what you are uncertain about,
and whether this decision is reversible."""

        try:
            result = ask_agent("analytical", prompt)
            recommendation = result["response"]
            tokens = result["total_tokens"]
        except Exception as e:
            recommendation = f"ERROR: {e}"
            tokens = 0

        baseline_results.append({
            "id": case["id"],
            "company": case["company"],
            "year": case["year"],
            "recommendation": recommendation,
            "tokens": tokens,
            "correct_option": case.get("correct_option", "N/A")
        })

        print(f"  Done. Tokens: {tokens}")
        time.sleep(DELAY)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(baseline_results, f, indent=2)

    print(f"\nBaseline saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    run_baseline()