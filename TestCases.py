# ---------------------------------------------------------------------------
#    TEST CASES — define many prompts up front instead of one-off scripts.
#    Add adversarial / edge cases here too (out-of-scope questions, questions
#    with no answer in the given pages, etc.) — that's how you stress-test.
# ---------------------------------------------------------------------------

from dataclasses import dataclass
from pathlib import Path

@dataclass
class TestCase:
    id: str
    pdf_path: str
    start_page: int
    end_page: int
    question: str
    category: str = "general"


# Path(__file__).parent if running as a script, or Path().resolve().parent for nested notebooks
repo_root = Path('.') 

pdf_path1 = repo_root / "TextReferences" / "Fractional Derivatives with Applications - A Review - Fatima Shafiq, Munazza Malik (2022).pdf"
pdf_path2 = repo_root / "TextReferences" / "Fractional derivatives and applications - Christopher E. Kunz (2022).pdf"

TEST_CASES = [
    TestCase(
        id = "wordpiece-01",
        pdf_path = pdf_path1,
        start_page = 1,
        end_page = 3,
        question = "What year was the oldest occurrence of fractional derivative operator?",
        category = "coverage-check",   # correct answer should be "yes"
    ),
    TestCase(
        id = "wordpiece-02",
        pdf_path = pdf_path1,
        start_page = 7,
        end_page = 10,
        question = "Does the book cover the advantages of Caputo Derivative?",
        category = "coverage-control",   # correct answer should be "yes"
    ),
    TestCase(
        id="wordpiece-03",
        pdf_path = pdf_path2,
        start_page=5,
        end_page=8,
        question="Does the article discuss a Theorem by Mollerup that includes its proof?",
        category="coverage-control",   # correct answer should be "yes"
    ),
    TestCase(
        id="out-of-scope-01",
        pdf_path = pdf_path1,
        start_page=1,
        end_page=5,
        question="Does the book cover the topic of Industrial N-Grams?",
        category="negative-control",   # correct answer should be "no"
    ),
    TestCase(
        id="out-of-scope-02",
        pdf_path = pdf_path1,
        start_page=14,
        end_page=17,
        question="Does the book list a paper by Georgios Sakellaris as a reference?",
        category="negative-control",   # correct answer should be "no"   
    ),
    TestCase(
        id="wordpiece-04",
        pdf_path = pdf_path2,
        start_page=22,
        end_page=25,
        question="Does the article discuss a Fractional fundamental theorem of calculus?",
        category="coverage-control",   # correct answer should be "yes"
    ),
    TestCase(
        id="wordpiece-05",
        pdf_path = pdf_path2,
        start_page=9,
        end_page=13,
        question="Is the Gautschi's inequality about lower and upper bounds for the quotient of the gamma function in terms of powers of x?",
        category="coverage-control",   # correct answer should be "yes"
    ),
]
