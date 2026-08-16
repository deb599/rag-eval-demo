"""
DeepEval pytest suite for the tiny cafe bot, judged by a local Ollama model (no key).

Run (after `ollama pull llama3.1` finishes and the model is available):
    export PATH="$HOME/Library/Python/3.9/bin:$PATH"
    deepeval test run test_cafe.py

Each answered case is checked two ways:
  - Faithfulness  = grounded  (claims backed by the retrieved line)
  - AnswerRelevancy = complete (the answer addresses the question)
The 'almond croissants' case is grounded but off-topic, so it FAILS relevancy.
DeepEval prints a reason under each score - that reason is your trace.
"""
import re, math, os
from collections import Counter
import pytest
from deepeval import assert_test
from deepeval.test_case import LLMTestCase
from deepeval.metrics import FaithfulnessMetric, AnswerRelevancyMetric

# --- local judge model, no key ---
def _judge():
    try:
        from deepeval.models import OllamaModel
        return OllamaModel(model="llama3.1")
    except Exception:
        from deepeval.models import LocalModel
        return LocalModel(model="llama3.1", base_url="http://localhost:11434/v1", api_key="ollama")
JUDGE = _judge()

# --- the same tiny cafe bot ---
THRESHOLD = 0.1
DECLINE = "I have no source for that."
SYN = {"saturday": "weekend", "sunday": "weekend"}
STOP = {"is","there","the","a","an","on","of","to","from","and","but","i",
        "you","with","at","for","do","does","can","are","free"}
def norm(t):
    t = SYN.get(t, t); return t[:-1] if len(t) > 3 and t.endswith("s") else t
def toks(s): return [norm(t) for t in re.findall(r"[a-z0-9]+", s.lower()) if t not in STOP]
def vec(s): return Counter(toks(s))
def cos(a, b):
    c = set(a) & set(b); num = sum(a[t]*b[t] for t in c)
    da = math.sqrt(sum(v*v for v in a.values())); db = math.sqrt(sum(v*v for v in b.values()))
    return num/(da*db) if da and db else 0.0
_here = os.path.dirname(os.path.abspath(__file__))
DOCS = [l.strip() for l in open(os.path.join(_here, "docs.txt")) if l.strip()]
DV = [vec(d) for d in DOCS]
def run(q):
    sim, doc = sorted(((cos(vec(q), dv), d) for dv, d in zip(DV, DOCS)), reverse=True)[0]
    return (doc if sim >= THRESHOLD else DECLINE), [doc]

QUESTIONS = [
    "What time does the cafe open on Saturday?",
    "Is there an extra charge for oat milk?",
    "Can I pay with a cheque?",
    "Is there free wifi?",
    "Do you serve almond croissants?",   # trap: shares 'almond', should decline
]

@pytest.mark.parametrize("question", QUESTIONS)
def test_cafe(question):
    ans, ctx = run(question)
    tc = LLMTestCase(input=question, actual_output=ans, retrieval_context=ctx)
    metrics = [FaithfulnessMetric(threshold=0.7, model=JUDGE, async_mode=False)]
    if ans != DECLINE:  # only ask "is it relevant" when the bot actually answered
        metrics.append(AnswerRelevancyMetric(threshold=0.7, model=JUDGE, async_mode=False))
    assert_test(tc, metrics)
