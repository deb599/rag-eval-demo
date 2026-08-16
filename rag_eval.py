import sys, re, math
from collections import Counter

THRESHOLD = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
DECLINE = "I have no source for that."

# tiny stand-in for better embeddings: map weekday names, strip simple plurals
SYN = {"saturday": "weekend", "sunday": "weekend"}
STOP = {"is","there","the","a","an","on","of","to","from","and","but","i","you","with","at","for","do","does","can","are","free"}
def norm(t):
    t = SYN.get(t, t)
    if len(t) > 3 and t.endswith("s"):
        t = t[:-1]
    return t
def toks(s):
    return [norm(t) for t in re.findall(r"[a-z0-9]+", s.lower()) if t not in STOP]
def vec(s):
    return Counter(toks(s))
def cosine(a, b):
    common = set(a) & set(b)
    num = sum(a[t]*b[t] for t in common)
    da = math.sqrt(sum(v*v for v in a.values()))
    db = math.sqrt(sum(v*v for v in b.values()))
    return num/(da*db) if da and db else 0.0

docs = [l.strip() for l in open("docs.txt") if l.strip()]
docvecs = [vec(d) for d in docs]
cases = []
for l in open("questions.txt"):
    l = l.strip()
    if not l or l.startswith("#"):
        continue
    q, exp = [x.strip() for x in l.split("|")]
    cases.append((q, exp))

def answer(q):
    qv = vec(q)
    scored = sorted(((cosine(qv, dv), d) for dv, d in zip(docvecs, docs)), reverse=True)
    top_sim, top_doc = scored[0]
    if top_sim >= THRESHOLD:
        return top_sim, top_doc, top_doc
    return top_sim, top_doc, DECLINE

print(f"THRESHOLD = {THRESHOLD}\n" + "="*70)
passed = 0
rows = []
for q, exp in cases:
    sim, src, ans = answer(q)
    ok = (ans == DECLINE) if exp == "DECLINE" else (exp.lower() in ans.lower())
    passed += ok
    rows.append((q, exp, ans, ok))
    print(f"Q: {q}")
    print(f"   top sim: {sim:.2f}   answer: {ans}")
    print(f"   expect : {exp}   -> {'PASS' if ok else 'FAIL'}\n")
print("="*70)
print(f"SCORE: {passed}/{len(cases)}")
