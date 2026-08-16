# Keyless automatic scoring with DeepEval + a local Ollama model.
#
# One-time setup:
#   1) Install Ollama from ollama.com, then:  ollama pull llama3.1
#   2) python3 -m venv .venv && source .venv/bin/activate
#   3) pip install -U deepeval
#   4) deepeval set-ollama -m llama3.1      # use the local model as the judge
# Run:
#   python deepeval_cafe.py
#
import re, math, os
from collections import Counter
from deepeval import evaluate
from deepeval.test_case import LLMTestCase
from deepeval.metrics import FaithfulnessMetric

# --- the same tiny cafe bot as rag_eval.py / provider.py ---
THRESHOLD = 0.1
DECLINE = "I have no source for that."
SYN = {"saturday": "weekend", "sunday": "weekend"}
STOP = {"is","there","the","a","an","on","of","to","from","and","but","i",
        "you","with","at","for","do","does","can","are","free"}
def norm(t):
    t = SYN.get(t, t)
    return t[:-1] if len(t) > 3 and t.endswith("s") else t
def toks(s):
    return [norm(t) for t in re.findall(r"[a-z0-9]+", s.lower()) if t not in STOP]
def vec(s):
    return Counter(toks(s))
def cos(a, b):
    c = set(a) & set(b); num = sum(a[t]*b[t] for t in c)
    da = math.sqrt(sum(v*v for v in a.values())); db = math.sqrt(sum(v*v for v in b.values()))
    return num/(da*db) if da and db else 0.0

here = os.path.dirname(os.path.abspath(__file__))
DOCS = [l.strip() for l in open(os.path.join(here, "docs.txt")) if l.strip()]
DV = [vec(d) for d in DOCS]
def run(q):
    sim, doc = sorted(((cos(vec(q), dv), d) for dv, d in zip(DV, DOCS)), reverse=True)[0]
    ans = doc if sim >= THRESHOLD else DECLINE
    return ans, [doc]  # answer, retrieval_context

QUESTIONS = [
    "What time does the cafe open on Saturday?",
    "Is there an extra charge for oat milk?",
    "Can I pay with a cheque?",
    "Is there free wifi?",
]

cases = []
for q in QUESTIONS:
    ans, ctx = run(q)
    cases.append(LLMTestCase(input=q, actual_output=ans, retrieval_context=ctx))

# Faithfulness = "grounded": every claim in the answer is backed by the retrieved context.
# This metric uses only the judge model, so no embeddings and no API key are needed.
# Use the local Ollama model as the judge, passed in directly (no key, no saved config needed).
try:
    from deepeval.models import OllamaModel
    judge = OllamaModel(model="llama3.1")
except Exception:
    # fallback: Ollama also exposes an OpenAI-compatible endpoint at /v1
    from deepeval.models import LocalModel
    judge = LocalModel(model="llama3.1", base_url="http://localhost:11434/v1", api_key="ollama")

evaluate(cases, [FaithfulnessMetric(threshold=0.7, model=judge, async_mode=False)])
