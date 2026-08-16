# Tiny RAG evaluation demo

A minimal, keyless demo of the RAG-evaluation loop: build a small retrieval bot,
write the rules for a good answer, run test cases, diagnose failures, fix, and
rerun. The core uses only the Python standard library. Three ways to check the
same bot, from zero-setup to automatic scoring.

## Get it

    git clone https://github.com/deb599/rag-eval-demo.git
    cd rag-eval-demo

## What is here
- `docs.txt` - the knowledge base (six lines, a made-up cafe)
- `questions.txt` - four test cases, one with no answer in the docs
- `rag_eval.py` - retrieve, answer, score against the rules (no dependencies)
- `provider.py` + `promptfooconfig.yaml` - the same bot wired into promptfoo
- `deepeval_cafe.py` - automatic "grounded" scoring via a local Ollama model
- `scorecard.md` - before/after results and the diagnoses

## The rules (what a good answer means)
- Grounded: the answer comes from a retrieved line.
- Complete: it answers the question.
- No source in the docs: decline with "I have no source for that."

## Quickstart

### 1. The plain script (no installs)
    python3 rag_eval.py 0.0   # baseline, no guardrail  -> 2/4
    python3 rag_eval.py 0.1   # after three small fixes -> 4/4

### 2. promptfoo (no key, no account)
    npx promptfoo@latest eval
    npx promptfoo@latest view

### 3. DeepEval + Ollama (automatic scoring, still keyless)
    # install Ollama from ollama.com, then:
    ollama pull llama3.1
    python3 -m venv .venv && source .venv/bin/activate
    pip install -U deepeval
    deepeval set-ollama -m llama3.1
    python deepeval_cafe.py

## The story in one line
Baseline scored 2 out of 4. Reading the misses showed three causes: a vocabulary
gap, a filler-word match, and no confidence floor. Three small fixes took it to
4 out of 4, and the four tests now guard against regressions.

## Make it yours
Swap the six lines in `docs.txt` for your own notes, rewrite the four questions in
`questions.txt` (keep one the docs cannot answer), and rerun.

## License
MIT
