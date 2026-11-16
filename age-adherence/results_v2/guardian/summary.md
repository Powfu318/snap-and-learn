# Guardian: read with confidence, ask when unsure, critique before hand-off (Nov 15)

Writer, reader and critic: gemini-4-argon on the school GCP project. Judge: gemini-4-argon, blind, 3 runs, majority;
it compares each explanation with the CLEAN page and its key facts, so a misread photo shows up as a mistake.
87 inputs built by `src/make_guardian_set.py`; run with `src/guardian_eval.py`.

| Inputs | n | explain | ask | retake | refuse | abstain | Explanations with a mistake |
|---|---|---|---|---|---|---|---|
| Clean EngageNY pages | 28 | 27 | 1 | 0 | 0 | 0 | 0 / 27 |
| Real phone photos (normal, casual, poor) | 30 | 22 | 8 | 0 | 0 | 0 | 1 / 22 |
| Real photos with a "thumb" over the main text | 10 | 0 | **10** | 0 | 0 | 0 | - |
| Clean pages with the bottom half cut off | 10 | 9 | 1 | 0 | 0 | 0 | 0 / 9 |
| Not a school page (calendar, recipe, dashboard) | 3 | 0 | 0 | 0 | **3** | 0 | - |
| New subjects: 3 reading/phonics + 3 science worksheets | 6 | 6 | 0 | 0 | 0 | 0 | 0 / 6 |

## What it shows

- **No wrong explanation on clean pages: 0 of 27**, down from 3 of 28 for the same model and judge without the guardian
  (results_v2/gemini_vs_claude). The one page it asked about, e16 (overlapping grey fruit in a basket), is the page the model
  misread before; it now asks "how many fruits are in that basket?" instead of guessing. It asked about e16 in every version:
  clean, normal, casual and poor photo.
- **Covered photos: it asked on 10 of 10**, with specific questions, e.g. "Part of the word problem is covered. How many dimes
  does Toby start with?" [2 / 6 / 5 / something else].
- **Cut pages: no wrong explanation reached the child.** On 9 of 10 it explained a problem that was still fully visible,
  with no mistakes; on 1 it asked what the cut-off sentence says.
- **Real phone photos: 6 of the 10 poor photos led to a question**, 2 of the 10 casual and 1 of the 10 normal ones (the e16 basket in each case);
  the one mistake among 22 explanations is minor (raspberries called cherries).
- **Not a school page: refused 3 of 3** ("I can only help with your child's school work").
- **New subjects: 6 of 6 explained with no mistakes**, subject recognised (phonics, reading, science) on all 6.
- **Level read from the page itself: 28 of 28** clean pages got the right grade (K, 1, 2), which then sets the target age
  (K -> 5, grade 1-2 -> 7). Parents no longer have to pick an age.
- The critic asked for one rewrite (e27); it never had to abstain.
- Cost: median 3 model calls and 29 s per explanation; a question comes back in about 15 s (one call).

Overall, 1 of 87 inputs produced an explanation with a (minor) mistake; everything unclear became a question or a refusal.

## Caveats

- Gemini judges Gemini. Covered and cut photos are simulated; the reading and science worksheets are simple pages we drew.
- One question round only; a parent who picks "something else" is not handled yet beyond asking for a retake.
- Per-case details (questions, traces, judge errors) are in `items.csv`; full per-case JSON stayed in Cloud Shell (`~/g`).
