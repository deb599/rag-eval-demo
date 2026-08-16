# Watch the retrieval trace: for each question, show what the bot considered,
# how strongly each line matched, what it picked, and why. No tools, no key.
import re, math, os
from collections import Counter

THRESHOLD = 0.1
DECLINE = "I have no source for that."
SYN = {"saturday": "weekend", "sunday": "weekend"}
STOP = {"is","there","the","a","an","on","of","to","from","and","but","i",
        "you","with","at","for","do","does","can","are","free"}
def norm(t):
    t = SYN.get(t, t); return t[:-1] if len(t) > 3 and t.endswith("s") else t
def toks(s):
    return [norm(t) for t in re.findall(r"[a-z0-9]+", s.lower()) if t not in STOP]
def vec(s): return Counter(toks(s))
def cos(a, b):
    c = set(a) & set(b); num = sum(a[t]*b[t] for t in c)
    da = math.sqrt(sum(v*v for v in a.values())); db = math.sqrt(sum(v*v for v in b.values()))
    return num/(da*db) if da and db else 0.0

here = os.path.dirname(os.path.abspath(__file__))
DOCS = [l.strip() for l in open(os.path.join(here, "docs.txt")) if l.strip()]
QS = [l.split("|")[0].strip() for l in open(os.path.join(here, "questions.txt"))
      if l.strip() and not l.startswith("#")]

for q in QS:
    ranked = sorted(((cos(vec(q), vec(d)), d) for d in DOCS), reverse=True)
    print(f"\nQ: {q}")
    print("  retrieval trace (top 3):")
    for sim, d in ranked[:3]:
        print(f"    {sim:.2f}  {d}")
    top_sim, top_doc = ranked[0]
    if top_sim >= THRESHOLD:
        print(f"  decision: answer from top line (sim {top_sim:.2f} >= {THRESHOLD})")
        print(f"  answer:   {top_doc}")
    else:
        print(f"  decision: top sim {top_sim:.2f} < {THRESHOLD}, so decline")
        print(f"  answer:   {DECLINE}")
