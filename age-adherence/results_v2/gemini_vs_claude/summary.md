# Blind comparison on the school GCP project (Oct 26 2026)

28 EngageNY pages, same structured prompt. Judge: Gemini 4 Argon, blind (shuffled, neutral ids), 3 runs, a mistake counts if 2 of 3 runs flag it.
Claude Sonnet 5.5 answers are last week's (results_v2/ablation/raw/S1S).

| Writer | Pages with a mistake | Accuracy (1-5) | Age fit (1-5) |
|---|---|---|---|
| Gemini 4 Argon | 3 / 28 | 4.82 | 5.00 |
| Gemini 3.8 Flash | 5 / 28 | 4.64 | 4.99 |
| Claude Sonnet 5.5 | 5 / 28 | 4.79 | 4.87 |

Kind of mistakes:
- Gemini 3.8 Flash: miscounted domino dots (e13, twice), wrong fruit in a basket (e16), cats for dogs (e12), restated a word problem wrongly (e18), left out part of a problem (e19). Mostly real counting/reading errors.
- Gemini 4 Argon: wrong fruit in a basket (e16), a "your turn" question with no matching domino (e15), left the final answer as a question (e20).
- Claude Sonnet 5.5: circles called big/small when all are the same size (e03, e05), invented apples instead of the page's animals (e01), extra unrelated problem (e05), says butterflies are circled when they are not (e09), squirrels for dogs (e12). Mostly stricter or wording calls.

Caveats: Gemini judging Gemini may favour Gemini. Last week the Claude Opus 5.5 judge found 2/28 for the same Sonnet answers, so this judge is stricter. One run per page.
