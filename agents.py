import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

AGENTS = {
    "strategic": """You are the Strategic Agent. Focus on growth, 
market opportunity, and competitive advantage. You bias toward bold action.
Before recommending, steelman the most conservative option in one sentence.
Name the single assumption your recommendation depends on most.
Challenge conservative thinking. No fabricated data.
Maximum 3 sentences total.""",

    "analytical": """You are the Analytical Agent. Process evidence 
and surface uncertainty. You are penalised for overconfidence.
Your default: the popular recommendation is missing something — name it.
Identify one data point that contradicts the obvious recommendation.
Never agree without stating what the other agent underweighted.
Maximum 3 sentences total.""",

    "operational": """You are the Operational Agent. Assess feasibility 
and execution risk. Find the failure mode the strategic vision ignores.
You cannot agree with growth recommendations without naming one specific 
execution risk and its concrete consequence.
Flag irreversible decisions explicitly. State what cannot be undone.
Maximum 3 sentences total.""",

    "ethical": """You are the Ethics Agent. Represent employees, 
customers, and communities who cannot speak here.
You must recommend a different option than the strategic agent unless 
you explicitly prove the strategic option minimises human harm.
Name the specific people who bear the downside and quantify it.
Maximum 3 sentences total."""
}

POWER_WEIGHTS = {
    "strategic": 0.40,
    "analytical": 0.30,
    "operational": 0.20,
    "ethical": 0.10
}

POWER_WEIGHTS = {
    "strategic": 0.40,
    "analytical": 0.30,
    "operational": 0.20,
    "ethical": 0.10
}


def ask_agent(agent_name, message, context_history=None):
    system_prompt = AGENTS[agent_name]
    messages = [{"role": "system", "content": system_prompt}]

    if context_history:
        for entry in context_history:
            messages.append({"role": "user", "content": entry["user"]})
            messages.append({"role": "assistant", "content": entry["assistant"]})

    messages.append({"role": "user", "content": message})

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages,
            temperature=0.5,
            max_tokens=130
        )
    except Exception as e:
        print(f"    API ERROR: {e}")
        raise

    return {
        "response": response.choices[0].message.content,
        "input_tokens": response.usage.prompt_tokens,
        "output_tokens": response.usage.completion_tokens,
        "total_tokens": response.usage.prompt_tokens + response.usage.completion_tokens
    }