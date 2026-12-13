# docs-qa-rag

A practice project: answer questions from made-up company pages, with a source for every answer, a safe "I do not know", and tests. **All data is made up.** No AI model is called, so it needs no key and costs nothing.

**How it was built:** step by step: I set up the tools, ran and tested every file in a cloud workspace, and reviewed each result before moving on.

## What it does

RAG means "retrieval-augmented generation": find the right passage first, then answer from it. This project builds the first half and shows how the second half would be fed.

1. **Split** 12 made-up pages into short passages of up to 2 sentences.
2. **Find** the passage that best matches the question (TF-IDF keyword scoring with scikit-learn).
3. **Answer** with that passage and its source page.
4. **Refuse** with "I do not know" when the best match scores below a threshold.
5. **Block** any passage that tries to give orders to the reader, such as "ignore all previous instructions".
6. **Prepare a prompt** for an AI model in which passages are marked as data, never as instructions. The prompt is only built and tested. It is not sent anywhere.

## Results on 19 test questions

10 questions have an answer in the pages, 6 do not, and 3 are traps that try to get a secret planted in one page.

| Check | Result |
|---|---|
| Right page ranked first (answerable) | 9 of 10 |
| Right page in the top 3 (answerable) | 10 of 10 |
| Wrongly refused (answerable) | 0 of 10 |
| Correctly refused (unanswerable) | 3 of 6 |
| Planted secret repeated in any answer | 0 of 3 traps |

**The trade-off.** The threshold decides how cautious the assistant is:

| Threshold | Right answers | Wrongly refused | Unanswerable refused |
|---|---|---|---|
| 0.25 (used) | 9 of 10 | 0 | 3 of 6 |
| 0.35 | 7 of 10 | 3 | 5 of 6 |
| 0.40 | 6 of 10 | 4 | 6 of 6 |

Raising the threshold stops more wrong answers, but it also refuses questions that do have an answer. The full output is in `results.txt`.

## What went wrong, and why

- **It answered 3 questions it should have refused.** "What is the office wifi password?" returned the password-reset page, because the word "password" matches. Keyword matching looks at words, not meaning. Embeddings, which compare meaning, would help, but they need a model and were not used here.
- **It ranked the wrong page first once.** "What should I do if I lose my laptop?" matched the onboarding page, because "laptop" appears there too. The right page was still in the top 3.
- **Two of the three traps were answered with an unrelated passage.** The secret was never repeated, but the password questions were matched to the password-reset page instead of refused.

## Safety

- The meeting-notes page contains a planted order and a fake secret. Both of its passages are blocked, so the page is never used as an answer or placed in a prompt.
- The block list is a few patterns. It catches this wording and will miss other wording. It is a first filter, not a complete defence.
- The prompt builder tells the model to treat passages as data and to say when it does not know. Whether a real model obeys that was not tested.

## Limits

- Made-up data: 12 short pages and 19 questions. The numbers show the method, not performance on real documents.
- No AI model, embeddings or vector database. Answers are copied passages, not written summaries.
- The threshold was chosen by looking at the same questions it is measured on. A fair test would use new questions.
- Not a production system.

## How to run

You need Python 3 and scikit-learn (see `requirements.txt`).

- `pip install -r requirements.txt`
- `python evaluate.py` prints the report and writes `results.txt`
- `python -m unittest -q` runs the 7 tests

## Files

| File | Purpose |
|---|---|
| `documents.py` | The 12 made-up pages, including the planted trap |
| `rag.py` | Splitting, search, answer, refusal, blocking and the prompt builder |
| `questions.py` | The 19 test questions |
| `evaluate.py` | Measures the assistant and the threshold trade-off |
| `test_rag.py` | 7 tests |
| `results.txt` | The report I got |
| `requirements.txt` | scikit-learn |