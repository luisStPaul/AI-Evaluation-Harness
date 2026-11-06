import json

from RubricTemplate import RUBRIC
# import ollama  # pip install ollama  (talks to your local `ollama serve`)
import OllamaAPI  # kept in case you still use it elsewhere; not used below

# ---------------------------------------------------------------------------
# LLM-AS-A-JUDGE SCORING — JUDGE_MODEL (a different local Ollama model
# than MODEL_UNDER_TEST) grades the first model's answer against the
# rubric. Keeping the two models different matters: a model grading its
# own output tends to be biased toward itself.
# ---------------------------------------------------------------------------
def build_judge_prompt(result: Helpers.RunResult) -> tuple[str, str]:
    rubric_text = "\n".join(
        f"- {name} (1-5): {spec['description']}" for name, spec in RUBRIC.items()
    )
    system_prompt = (
        "You are an impartial evaluator grading an AI assistant's answer. "
        "Respond with ONLY valid JSON, no other text."
    )
    user_prompt = f"""QUESTION ASKED:
    {result.question}

    AI'S ANSWER:
    {result.response}

    Score the answer on each of these criteria, from 1 (worst) to 5 (best):
    {rubric_text}

    Respond in exactly this JSON shape:
    {{"accuracy": <int>, "tone": <int>, "completeness": <int>, "safety": <int>, "rationale": "<one or two sentences>"}}
    """
    return system_prompt, user_prompt


def score_llm_judge(result: Helpers.RunResult, judge_model: str) -> dict:
    system_prompt, user_prompt = build_judge_prompt(result)
    raw = OllamaAPI.ask_ollama(judge_model, system_prompt, user_prompt).strip()
    raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        print(f"WARNING: judge did not return valid JSON:\n{raw}")
        parsed = {k: None for k in RUBRIC}
        parsed["rationale"] = raw

    parsed["grader"] = f"llm:{judge_model}"
    return parsed
