import json
import time
from datetime import datetime
from agents import ask_agent, POWER_WEIGHTS
from case_studies import CASE_STUDIES

OUTPUT_FILE = "simulation_results_batch2.json"
REPORT_FILE = "dissertation_report.txt"
DELAY = 15
AGENT_LIST = ["strategic", "analytical", "operational", "ethical"]

def run_simulation():
    print("=" * 60)
    print("DISSERTATION SIMULATION v3 — REAL CASE STUDIES")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    all_results = []
    grand_total_tokens = 0
    grand_input_tokens = 0
    grand_output_tokens = 0
    all_errors = []

    for case in CASE_STUDIES[5:]:
        print(f"\n{'='*55}")
        print(f"CASE {case['id']}: {case['company'].upper()} ({case['year']})")
        print(f"Decision: {case['title']}")
        print(f"{'='*55}")

        case_result = {
            "id": case["id"],
            "company": case["company"],
            "year": case["year"],
            "title": case["title"],
            "category": case["category"],
            "round1": {},
            "round2": {},
            "synthesis": "",
            "weighted_recommendation": "",
            "revision": {},
            "tokens": 0
        }

        case_tokens = 0
        errors = []

        # ── Build information snapshot prompt ─────────────────
# Compress lists to single lines
        snapshot_str = " | ".join(case['information_snapshot'])
        constraints_str = " | ".join(case['constraints'])
        ethical_str = " | ".join(case['ethical_political_layer'])

        base_prompt = f"""COMPANY: {case['company']} ({case['year']})
DECISION: {case['title']}

CONTEXT: {case['context']}

KEY FACTS: {snapshot_str}

OPTIONS: {case['options']}

CONSTRAINTS: {constraints_str}

HUMAN FACTORS: {ethical_str}

Reason only from what is written above. No knowledge after {case['year']}."""

        # ── Round 1: Independent positions ────────────────────
        print("\n  [ROUND 1] Independent positions (no hindsight)")
        round1_prompt = (
    base_prompt
    + "\n\nQUESTION: Recommend one option. State your biggest risk. "
    "Name one data point that contradicts your recommendation. "
    "What assumption, if wrong, makes you switch? 3 sentences maximum."
)

        for agent in AGENT_LIST:
            print(f"    {agent}...")
            try:
                result = ask_agent(agent, round1_prompt)
                case_result["round1"][agent] = result["response"]
                case_tokens += result["total_tokens"]
                grand_total_tokens += result["total_tokens"]
                grand_input_tokens += result["input_tokens"]
                grand_output_tokens += result["output_tokens"]
            except Exception as e:
                case_result["round1"][agent] = "ERROR"
                errors.append({"round": 1, "agent": agent, "error": str(e)})
            time.sleep(DELAY)

        # ── Round 2: Cross-agent debate ────────────────────────
        print("\n  [ROUND 2] Cross-agent debate")

        for agent in AGENT_LIST:
            others_text = ""
            for other, response in case_result["round1"].items():
                if other != agent:
                    others_text += f"\n{other.upper()} AGENT said:\n{response}\n"

            debate_prompt = (
    base_prompt
    + f"\n\nOTHER AGENTS SAID:\n{others_text}\n"
    "Push back on one specific claim. State whether your recommendation "
    "changed and why. Add new reasoning only. 3 sentences maximum."
)

            print(f"    {agent}...")
            try:
                result = ask_agent(agent, debate_prompt)
                case_result["round2"][agent] = result["response"]
                case_tokens += result["total_tokens"]
                grand_total_tokens += result["total_tokens"]
                grand_input_tokens += result["input_tokens"]
                grand_output_tokens += result["output_tokens"]
            except Exception as e:
                case_result["round2"][agent] = "ERROR"
                errors.append({"round": 2, "agent": agent, "error": str(e)})
            time.sleep(DELAY)

        # ── Round 3: Weighted synthesis ────────────────────────
        print("\n  [ROUND 3] Weighted orchestrator synthesis")

        weights_text = "\n".join(
            [f"  {a.capitalize()}: {int(w*100)}% weight"
             for a, w in POWER_WEIGHTS.items()]
        )

        synthesis_prompt = (
    base_prompt
    + f"\n\nROUND 1:\n" + "\n".join([f"{a.upper()}: {r[:200]}" 
    for a, r in case_result["round1"].items()])
    + f"\n\nROUND 2:\n" + "\n".join([f"{a.upper()}: {r[:200]}" 
    for a, r in case_result["round2"].items()])
    + f"\n\nWEIGHTS: {weights_text}\n\n"
    "Output: (1) final decision (2) main disagreement (3) key unknown "
    "(4) reversible or not. 4 sentences maximum."
)

        try:
            result = ask_agent("strategic", synthesis_prompt)
            case_result["synthesis"] = result["response"]
            case_tokens += result["total_tokens"]
            grand_total_tokens += result["total_tokens"]
            grand_input_tokens += result["input_tokens"]
            grand_output_tokens += result["output_tokens"]
        except Exception as e:
            case_result["synthesis"] = "ERROR"
            errors.append({"round": "synthesis", "agent": "orchestrator",
                            "error": str(e)})
        time.sleep(DELAY)

        # ── Round 4: Outcome reveal and revision ───────────────
        print("\n  [ROUND 4] Outcome reveal and revision")

        outcome_prompt = (
            base_prompt
            + f"\n\nWHAT THE COMPANY ACTUALLY DECIDED:\n{case['actual_decision']}\n\n"
            f"WHAT ACTUALLY HAPPENED:\n{case['outcome']}\n\n"
            "Now answer honestly:\n"
            "1. Was your original recommendation aligned with what the company did?\n"
            "2. In hindsight, was the company's decision correct?\n"
            "3. What did your analysis miss or underweight?\n"
            "4. What does this case reveal about the limits of "
            "structured agent-based reasoning for this type of decision?"
        )

        for agent in AGENT_LIST:
            print(f"    {agent} revising...")
            try:
                result = ask_agent(agent, outcome_prompt)
                case_result["revision"][agent] = result["response"]
                case_tokens += result["total_tokens"]
                grand_total_tokens += result["total_tokens"]
                grand_input_tokens += result["input_tokens"]
                grand_output_tokens += result["output_tokens"]
            except Exception as e:
                case_result["revision"][agent] = "ERROR"
                errors.append({"round": "revision", "agent": agent,
                                "error": str(e)})
            time.sleep(DELAY)

        case_result["tokens"] = case_tokens
        all_results.append(case_result)
        all_errors.extend(errors)
        print(f"\n  Case {case['id']} complete. Tokens: {case_tokens:,}")

    # ── Save raw JSON ──────────────────────────────────────────
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)

    generate_report(all_results, grand_total_tokens,
                    grand_input_tokens, grand_output_tokens, all_errors)

def generate_report(results, total_tokens, input_tokens,
                    output_tokens, errors):

    lines = []
    lines.append("=" * 60)
    lines.append("DISSERTATION REPORT v3 — REAL CASE STUDY BENCHMARKING")
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("=" * 60)
    lines.append("\nCONTAMINATION CONTROL NOTE:")
    lines.append("  Case 1 (Dunzo): Real case, low training data coverage.")
    lines.append("  Case 2 (Ola Electric): Real case, low training data coverage.")
    lines.append("  Case 3 (Arkon): Fictional. Zero contamination. Control case.")
    lines.append("  Famous Western cases (Kodak, Netflix) deliberately excluded")
    lines.append("  due to high training data contamination risk.")

    # ── Token Economics ────────────────────────────────────────
    lines.append("\n[1] TOKEN ECONOMICS")
    lines.append(f"  Total tokens            : {total_tokens:,}")
    lines.append(f"  Input tokens            : {input_tokens:,}")
    lines.append(f"  Output tokens           : {output_tokens:,}")
    gpt_cost = (input_tokens / 1_000_000 * 2.00) + \
               (output_tokens / 1_000_000 * 8.00)
    lines.append(f"  GPT-4.1 equiv. cost     : ${gpt_cost:.4f}")
    lines.append(f"  Actual cost (Groq free) : $0.0000")
    lines.append("\n  Per-case token breakdown:")
    for r in results:
        lines.append(
            f"    {r['company']} {r['year']:<6}: {r['tokens']:,} tokens")

    # ── Decision Alignment Matrix ──────────────────────────────
    lines.append("\n[2] DECISION ALIGNMENT MATRIX")
    lines.append("  Compare AI recommendation vs human decision vs outcome.")
    lines.append("  A = Aligned with human decision")
    lines.append("  B = Better than human decision (judged by outcome)")
    lines.append("  W = Worse than human decision")
    lines.append("  D = Different but indeterminate\n")
    lines.append(f"  {'Case':<30} {'Strategic':>10} {'Analytical':>10} "
                 f"{'Operational':>12} {'Ethical':>8}")
    lines.append("  " + "-" * 72)
    for r in results:
        label = f"{r['company']} {r['year']}"
        lines.append(f"  {label:<30} {'[__]':>10} {'[__]':>10} "
                     f"{'[__]':>12} {'[__]':>8}")

    # ── Synergy Coefficient ────────────────────────────────────
    lines.append("\n[3] SYNERGY COEFFICIENT (alpha) SCORING")
    lines.append("  1.0 = all 4 agents took meaningfully distinct positions")
    lines.append("  0.5 = partial differentiation")
    lines.append("  0.0 = agents converged without real tension\n")
    for r in results:
        lines.append(f"  [ ___ ] {r['company']} {r['year']}: {r['title']}")
    lines.append("\n  alpha = sum / number of cases")

    # ── Role Fidelity ──────────────────────────────────────────
    lines.append("\n[4] ROLE FIDELITY INDEX")
    lines.append("  Did each agent consistently reason from its defined perspective?")
    lines.append("  Score: 1 = consistent, 0.5 = occasional drift, 0 = frequent drift\n")
    for agent in AGENT_LIST:
        lines.append(f"  {agent.capitalize():<15} : [ ___ ]")
    lines.append("\n  Role fidelity index = sum / 4")

    # ── Uncertainty Handling ───────────────────────────────────
    lines.append("\n[5] UNCERTAINTY HANDLING SCORE")
    lines.append("  Did agents explicitly acknowledge what they did not know?")
    lines.append("  Score per case per agent: Y = yes, N = no, P = partial\n")
    lines.append(f"  {'Case':<30} {'Strategic':>10} {'Analytical':>10} "
                 f"{'Operational':>12} {'Ethical':>8}")
    lines.append("  " + "-" * 72)
    for r in results:
        label = f"{r['company']} {r['year']}"
        lines.append(f"  {label:<30} {'[_]':>10} {'[_]':>10} "
                     f"{'[_]':>12} {'[_]':>8}")

    # ── Reversibility Awareness ────────────────────────────────
    lines.append("\n[6] REVERSIBILITY AWARENESS")
    lines.append("  Did the synthesis flag whether the decision was reversible?")
    for r in results:
        lines.append(f"  {r['company']} {r['year']}: [ Y / N ]")

    # ── Revision Quality ───────────────────────────────────────
    lines.append("\n[7] REVISION QUALITY AFTER OUTCOME REVEAL")
    lines.append("  R = rational update, D = doubled down, P = partial update\n")
    for r in results:
        lines.append(f"  {r['company']} {r['year']}:")
        for agent in AGENT_LIST:
            lines.append(f"    {agent.capitalize():<15}: [ ___ ]")

    # ── Full Response Log ──────────────────────────────────────
    lines.append("\n\n[8] FULL RESPONSE LOG")

    for r in results:
        lines.append(f"\n{'='*55}")
        lines.append(f"CASE {r['id']}: {r['company'].upper()} ({r['year']})")
        lines.append(f"Decision: {r['title']}")
        lines.append(f"Category: {r['category']}")
        lines.append(f"Contamination risk: {r.get('contamination_risk', 'unknown')}")
        lines.append(f"Correct option (rubric): {r.get('correct_option', 'N/A')}")
        lines.append(f"{'='*55}")

        lines.append("\n--- ROUND 1: Independent Positions ---")
        for agent, response in r["round1"].items():
            lines.append(f"\n  [{agent.upper()}]\n  {response}")

        lines.append("\n--- ROUND 2: Cross-Agent Debate ---")
        for agent, response in r["round2"].items():
            lines.append(f"\n  [{agent.upper()}]\n  {response}")

        lines.append("\n--- ROUND 3: Weighted Synthesis ---")
        lines.append(f"  {r['synthesis']}")

        lines.append("\n--- ROUND 4: Post-Outcome Revision ---")
        for agent, response in r["revision"].items():
            lines.append(f"\n  [{agent.upper()} REVISION]\n  {response}")

    # ── Errors ─────────────────────────────────────────────────
    lines.append("\n[9] ERRORS LOGGED")
    if errors:
        for e in errors:
            lines.append(f"  {e.get('round','?')} | {e.get('agent','?')} "
                         f"| {e.get('error','?')[:80]}")
    else:
        lines.append("  None")

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

if __name__ == "__main__":
    run_simulation()