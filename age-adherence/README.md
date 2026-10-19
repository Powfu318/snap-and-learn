# Age-adherence pipeline: textbook page → kid explainer → scoring

Takes a photo of a K-2 math textbook page, generates explainer narration for a 5-8 year old,
and scores how age-appropriate it is, comparing our structured approach against regular LLM calls.

## Conditions compared

| Code | What it is |
|---|---|
| B0 | Naive prompt: "Explain this textbook page." |
| B1 | Age-told prompt: "Explain this textbook page to my 6-year-old child." |
| S  | Structured prompt (`src/prompts.py`): K-2 writing rules + JSON storyboard output |
| SL | S + loop: readability check + fact check, rewrite up to 2 times, keep a rewrite only if it scores better |
| S2 | v2: a page-reader call (problems, counts checked twice, answers, the page's strategy), then a writer prompt with full context (child, product, page reading, how to teach this page) |
| SL2 | S2 + loop, fact-checked against the model's own page reading instead of our hand labels |

## Metrics

- Readability (from the advisor): Flesch-Kincaid Grade, Flesch Reading Ease, Gunning Fog, Dale-Chall, Spache
- Structure: words, average and longest sentence length, % 3+ syllable words, % unfamiliar words
- Answer check: does the narration mention the page's answer
- LLM judge (blind, shuffled candidates, 1-5): age fit, accuracy, focus, engagement, plus a list of factual errors

Dale-Chall and Spache are computed in `src/metrics.py` rather than by `textstat`, because `textstat`
counts every digit and every inflected easy word ("dots", "counting") as difficult, which badly
distorts short math narration. Spache uses the revised 1974 formula with the Dale-Chall familiar-word
list standing in for the Spache list. K-2 thresholds are in `metrics.THRESHOLDS`.

## Files

```
pages/            38 test pages: p01 real Illustrative Mathematics page; p02-p10 original, rendered by src/render_pages.py;
                  pages/engageny/ 28 real EngageNY / Eureka Math student pages (CC BY-NC-SA 3.0)
sources/engageny/ the 8 EngageNY lesson PDFs the pages were taken from
pages/pages.json  labels: set, grade, Common Core standard, key facts, answers
src/prompts.py    all prompts (baselines, structured, rewrite, judge)
src/metrics.py    readability + structure metrics, rewrite feedback
src/llm.py        Anthropic or any OpenAI-compatible API (OpenAI, Gemini, Groq, Cerebras, OpenRouter...)
src/pipeline.py   generate (B0, B1, S, SL) and judge
src/evaluate.py   per-item and summary CSVs, markdown tables (overall and per page set), cost table, chart
src/plot_judge.py judge-score and error-rate chart
results/          pilot outputs (no API key; see below)
results_api/      API runs 1-3 on the 10 original pages
results_api2/     API runs 1-2 on the 28 EngageNY pages, plus run1_opusjudge (independent Opus re-judge)
results_all/      combined final tables: summary.md, summary_<set>.md, cost.md, charts, per_item.csv
```

## Run it

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...            # or OPENAI_API_KEY (+ OPENAI_BASE_URL for Gemini/Groq/Cerebras/...)
# v2 setup: newer generator (Sonnet 5.5), independent final judge (Opus 5.5)
python src/pipeline.py generate --model claude-sonnet-5-5 --judge-model claude-sonnet-5-5 --conditions B1 S2 SL2 --set engageny --out results_v2/run1
python src/pipeline.py judge    --model claude-opus-5-5 --conditions B1 S2 SL2 --repeats 3 --set engageny --out results_v2/run1
python src/evaluate.py results_api/run1 results_api/run2 results_api/run3 results_api2/run1 results_api2/run2 --out results_all
python src/plot_judge.py results_all
```

Use a different (stronger) model for the judge than for generation. To add pages, drop images into
`pages/` and add a record to `pages/pages.json`.

## About the pilot results in `results/`

The pilot was run without an API key: the generator was Claude Haiku 4.5 and the judge Claude Sonnet,
each called as an isolated instance given exactly the prompts in `src/prompts.py`. Re-run with the commands
above for the final numbers. The SL condition was only exercised on the 2 pages where the judge found
errors (`results/judge_raw_sl/`).

## Final results (results_all/summary.md, 86 explanations per condition)

| | Naive | Age-told | Structured | Structured + loop |
|---|---|---|---|---|
| Passing the K-2 rule | 0% | 14% | 98% | 98% |
| Judge age fit (1-5) | 1.03 | 2.41 | 4.41 | 4.62 |
| Judge accuracy (1-5) | 2.81 | 2.84 | 3.33 | 4.52 |
| With a factual error | 84% | 81% | 62% | 33% |

Cost per explanation: about $0.004 (structured) and $0.029 (structured + loop); see results_all/cost.md.
