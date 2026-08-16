# Scorecard — tiny RAG eval demo

Corpus: 6 sentences (Duck & Bean Cafe policy).
Rubric: an answer must be grounded (drawn from a retrieved line) and complete
(answers the question). When no line covers the question, the bot declines.

## Run 1 — baseline (raw matching, no guardrail): 2/4
- Saturday hours: FAIL. Retrieved the weekday line ("Saturday" is absent from the docs).
- Oat milk: PASS.
- Cheque: PASS, but fragile (similarity 0.00, matched only by substring).
- Wifi: FAIL. Answered confidently from an unrelated line; no source exists.

## Diagnoses
- Vocabulary gap: "Saturday" vs "weekend", "cheque" vs "cheques".
- Filler-word match: "is" linked the wifi question to the hours line.
- No confidence floor, so weak matches still answered.

## Fixes (eval-driven)
1. Light normalization: map weekday names to "weekend", strip simple plurals.
2. Stopword removal: drop filler words so fake matches fall to zero.
3. Confidence threshold (0.1): below it, decline instead of guessing.

## Run 2 — after fixes: 4/4
- Saturday hours: PASS (0.55) -> weekend line, 8am.
- Oat milk: PASS (0.71).
- Cheque: PASS (0.29), a solid match now.
- Wifi: PASS (0.00) -> "I have no source for that."

The same 4 test cases now guard the pipeline: change the retriever later, rerun, catch a regression.
