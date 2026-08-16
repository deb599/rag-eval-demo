import re, math, os
from collections import Counter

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
def cosine(a, b):
    common = set(a) & set(b)
    num = sum(a[t]*b[t] for t in common)
    da = math.sqrt(sum(v*v for v in a.values())); db = math.sqrt(sum(v*v for v in b.values()))
    return num/(da*db) if da and db else 0.0

_here = os.path.dirname(os.path.abspath(__file__))
DOCS = [l.strip() for l in open(os.path.join(_here, "docs.txt")) if l.strip()]
DV = [vec(d) for d in DOCS]

def call_api(prompt, options, context):
    qv = vec(prompt)
    sim, doc = sorted(((cosine(qv, dv), d) for dv, d in zip(DV, DOCS)), reverse=True)[0]
    return {"output": doc if sim >= THRESHOLD else DECLINE}
