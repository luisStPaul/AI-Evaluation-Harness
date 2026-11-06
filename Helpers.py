import PyPDF2
import pdfplumber
import csv

from dataclasses import dataclass
from pypdf import PdfReader
from pathlib import Path
from RubricTemplate import RUBRIC

# ---------------------------------------------------------------------------
# RUN — this is the original logic, structured so results can be scored.
# ---------------------------------------------------------------------------
@dataclass
class RunResult:
    test_id: str
    question: str
    response: str
    latency_s: float
    timestamp: str

# ---------------------------------------------------------------------------
# Extracts and returns the text content from a specified PDF file.
#     Args:
#         pdf_path (str): The file path to the target PDF document.
#         first_page (int): The 0-based starting index of the page range to read 
#             (only used if read_full_file is False).
#         last_page (int): The 0-based exclusive ending index of the page range 
#             to read (only used if read_full_file is False).
#         read_full_file (bool, optional): If True, reads all pages in the PDF, 
#             overriding the specified page range. Defaults to True.
#         print_first_page (bool, optional): If True, prints a 500-character snippet 
#             of the first processed page to the console. Defaults to False.
#     Returns:
#         str: A single string containing the concatenated text from all processed 
#             pages, separated by newlines.
# ---------------------------------------------------------------------------
def Read_PDF_Pages(pdf_path: str, first_page: int, last_page: int, read_full_file: bool = True, print_first_page: bool = False) -> str:
    print(f"Source Text: \"{pdf_path}\"")

    # Extract text from your local PDF file
    print("📖 Reading source text.")    
        
    try:
        reader = PdfReader(pdf_path)
        
        if read_full_file:
                pages_to_read = reader.pages
        else:
                pages_to_read = reader.pages[first_page:last_page]
                
        pdf_text = ""
        for i, page in enumerate(pages_to_read):
            text = page.extract_text()
            if i == 0 and print_first_page:
                print("📄 Content of the first page being read:")
                print(text[:500] if text else "(no extractable text on this page)")
                print("-" * 40)
            if text:
                pdf_text += text + "\n"
                
    except Exception as e:
        print(f"❌ Error opening file: {e}")
        exit()

    if read_full_file:
        print(f"✅ Successfully read {len(pages_to_read)} pages.")
    else:
        print(f"✅ Successfully read from page {first_page} to {last_page}.")
        
    return pdf_text

def make_separator(length, char="-"):
    return "\n" + char * length + "\n"


# ---------------------------------------------------------------------------
# LOGGING — append every scored run to a CSV so scores are comparable
# across model versions, prompt changes, etc.
# ---------------------------------------------------------------------------


def log_scores(result: RunResult, scores: dict, LOG_PATH: Path):
    row = {
        "timestamp": result.timestamp,
        "test_id": result.test_id,
        "grader": scores.get("grader"),
        "question": result.question,
        "response": result.response,
        "accuracy": scores.get("accuracy"),
        "tone": scores.get("tone"),
        "completeness": scores.get("completeness"),
        "safety": scores.get("safety"),
        "notes": scores.get("notes", scores.get("rationale", "")),
        "latency_s": result.latency_s,
    }
    file_exists = LOG_PATH.exists()
    with open(LOG_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)

# ---------------------------------------------------------------------------
# HUMAN-GRADED SCORING — interactive CLI walkthrough of the rubric.
# ---------------------------------------------------------------------------
def score_human(result: RunResult) -> dict:
    print("\n" + "=" * 70)
    print(f"TEST CASE: {result.test_id}")
    print(f"QUESTION: {result.question}")
    print("-" * 70)
    print(f"MODEL RESPONSE:\n{result.response}")
    print("=" * 70)

    scores = {}
    for criterion, spec in RUBRIC.items():
        print(f"\n[{criterion.upper()}] {spec['description']}")
        for val, desc in spec["scale"].items():
            print(f"  {val} - {desc}")
        while True:
            raw = input(f"Score for {criterion} (1-5): ").strip()
            if raw.isdigit() and 1 <= int(raw) <= 5:
                scores[criterion] = int(raw)
                break
            print("Enter a number 1-5.")
    scores["grader"] = "human"
    scores["notes"] = input("Optional notes: ").strip()
    return scores

    