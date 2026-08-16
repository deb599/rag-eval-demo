"""
Demo: trace the tiny cafe bot in Langfuse.

Setup:
  1) Free account at https://cloud.langfuse.com  (Google login with gmail works)
  2) Create a project -> Settings -> API Keys. Copy Public key, Secret key, Host.
  3) In your terminal:
       export LANGFUSE_PUBLIC_KEY=pk-lf-xxxx
       export LANGFUSE_SECRET_KEY=sk-lf-xxxx
       export LANGFUSE_HOST=https://cloud.langfuse.com    # use the host your dashboard shows
  4) pip install langfuse
  5) python3 langfuse_cafe.py
Then open Langfuse -> Tracing -> Traces to see each question, the lines retrieved, and the answer.
"""
import re, math, os
from collections import Counter

# @observe works across Langfuse versions; try the new import, fall back to the old.
try:
    from langfuse import observe, get_client
    def _flush(): get_client().flush()
except Exception:
    from langfuse.decorators import observe, langfuse_context
    def _flush(): langfuse_context.flush()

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

@observe()
def retrieve(question):
    ranked = sorted(((cos(vec(question), dv), d) for dv, d in zip(DV, DOCS)), reverse=True)
    return {
        "top_sim": round(ranked[0][0], 3),
        "top_line": ranked[0][1],
        "candidates": [{"sim": round(s, 3), "line": d} for s, d in ranked[:3]],
    }

@observe()
def answer(question):
    r = retrieve(question)
    return r["top_line"] if r["top_sim"] >= THRESHOLD else DECLINE

@observe()
def ask(question):
    return answer(question)

QUESTIONS = [
    "What time does the cafe open on Saturday?",
    "Is there an extra charge for oat milk?",
    "Can I pay with a cheque?",
    "Is there free wifi?",
    "Do you serve almond croissants?",
]

if __name__ == "__main__":
    for q in QUESTIONS:
        print(f"{q} -> {ask(q)}")
    _flush()
    print("\nDone. Open Langfuse -> Tracing -> Traces to see the timeline for each question.")
