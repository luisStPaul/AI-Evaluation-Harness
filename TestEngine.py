import time

from openai import OpenAI
from datetime import datetime
from Helpers import RunResult, Read_PDF_Pages, make_separator, log_scores
from TestCases import TestCase
from OllamaAPI import ask_ollama

def run_test_case(tc: TestCase, model_under_test : str) -> RunResult:
    pdf_text = Read_PDF_Pages(tc.pdf_path, tc.start_page, tc.end_page, False)
    start = time.time()
    system_prompt = (
                    "You are a strict reading assistant. Answer the user's question using ONLY "
                    "the provided text source. If the answer cannot be found in the source, "
                    "say 'I cannot find that in the document.'"
                )
    # "Answer the question using only the provided text excerpt."
    print(f"DEBUG: Question is: \n{tc.question}")
    user_prompt = f"TEXT EXCERPT:\n{pdf_text}\n\nQUESTION:\n{tc.question}"
    print(f"DEBUG: System Prompt is: \n{system_prompt}")
    print(f"DEBUG: user_prompt BEFORE is: \n{tc.question}")
    #response = OllamaAPI.ask_ollama_model_system_user(model_under_test, system_prompt, user_prompt)
    response = ask_ollama(model_under_test, pdf_text, tc.question)
    print(f"DEBUG: Response is: \n{response}")
    latency = time.time() - start
    return RunResult(
        test_id=tc.id,
        question=tc.question,
        response=response,
        latency_s=round(latency, 2),
        timestamp=datetime.now().isoformat(timespec="seconds"),
    )
