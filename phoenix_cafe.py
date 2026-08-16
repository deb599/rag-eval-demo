"""
Keyless local tracing with Arize Phoenix. No account, no key.

Setup (one time):
    pip install arize-phoenix arize-phoenix-otel opentelemetry-sdk
Run:
    python3 phoenix_cafe.py
It opens a local dashboard at http://localhost:6006 . Click a trace to see
ask -> retrieve -> answer, with the candidate lines and scores inside.
"""
import re, math, os
from collections import Counter

import phoenix as px
px.launch_app()  # local UI at http://localhost:6006, nothing leaves your machine

from phoenix.otel import register
register()  # point OpenTelemetry at the local Phoenix
from opentelemetry import trace
tracer = trace.get_tracer("cafe-bot")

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

def ask(question):
    with tracer.start_as_current_span("ask") as parent:
        parent.set_attribute("input.value", question)
        with tracer.start_as_current_span("retrieve") as rs:
            ranked = sorted(((cos(vec(question), dv), d) for dv, d in zip(DV, DOCS)), reverse=True)
            top_sim, top_line = ranked[0]
            rs.set_attribute("input.value", question)
            rs.set_attribute("output.value", "\n".join(f"{s:.2f}  {d}" for s, d in ranked[:3]))
        result = top_line if top_sim >= THRESHOLD else DECLINE
        parent.set_attribute("output.value", result)
        return result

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
    print("\nTraces are at http://localhost:6006")
    input("Press Enter to stop the local dashboard...")
