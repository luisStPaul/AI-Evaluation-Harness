"""
Evaluation harness for Ollama-based PDF Q&A pipeline.

Adds:
  1. A reusable rubric (accuracy, tone, completeness, safety)
  2. A TestCase format that can be reused for multiple prompts, not just one
  3. Human-graded scoring (interactive CLI)
  4. LLM-as-a-judge scoring (a second model grades the first model's answer)
  5. CSV logging so results accumulate across runs and are comparable over time

  Returns a structured result instead of only printing to the console.
"""

import sys
# Force the standard output stream to use UTF-8 layout explicitly
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


import time
from pathlib import Path
from dataclasses import dataclass
from TestCases import TestCase, TEST_CASES
from TestEngine import run_test_case
from Helpers import RunResult, Read_PDF_Pages, make_separator, log_scores, score_human
from JudgeModel import build_judge_prompt, score_llm_judge
from pypdf import PdfReader  # kept in case Helpers doesn't already use it


# ---------------------------------------------------------------------------
# PATH - path to the output folder with the file "eval_results.csv"
# NOTE: the test appends the run results to this file. It does not 
# delete the outputs from previous runs.  
# ---------------------------------------------------------------------------
LOG_PATH = Path("eval_results.csv")

# ---------------------------------------------------------------------------
# MODELS — two different local Ollama models: one under test, one judging.
# Run `ollama list` to see what you have pulled; `ollama pull <name>` to add.
# They must be different models, or the judge is grading its own homework.
# ---------------------------------------------------------------------------
MODEL_UNDER_TEST = "llama3.2"
JUDGE_MODEL = "mistral"

# ---------------------------------------------------------------------------
# MAIN — run every test case through: model -> human grade -> LLM judge
# ---------------------------------------------------------------------------   
if __name__ == "__main__":
    for tc in TEST_CASES:
        # Run each of the test cases by an AI model
        print(f"Running test case: {tc.id}")
        result = run_test_case(tc, MODEL_UNDER_TEST)
        
        # print to screen the AI model answer
        print("\n--- QUESTION ---")
        print(f"{tc.question}")
        print("\n--- AI ANSWER ---")
        print(result.response)

        # print to screen the score questions for user feedback
        # human_scores = score_human(result)
        # log_scores(result, human_scores)
        # print("\n--- HUMAN SCORES ---")
        # print(f"{human_scores}")

        # score the test result by a different AI model
        judge_scores = score_llm_judge(result, JUDGE_MODEL)
        log_scores(result, judge_scores, LOG_PATH)

        print("\n--- JUDGE SCORES ---")
        print(f"{judge_scores}")
        print(make_separator(80)) 
    
    print(f"All results appended to {LOG_PATH.resolve()}")