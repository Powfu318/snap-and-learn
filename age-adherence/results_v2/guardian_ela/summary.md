# Guardian on real English (ELA) homework pages

Advisor feedback (Nov 9): try subjects beyond math. These are 18 real worksheet pages from the openly licensed
Core Knowledge Language Arts (CKLA) workbooks, Kindergarten, Grade 1 and Grade 2 (6 pages each), chosen
automatically by `src/make_ela_set.py` (child pages only: no teacher notes, family letters or assessments).
No age was given: the guardian read the grade from each page itself.

Writer and critic: gemini-4-argon. Judge: gemini-4-argon, blind, 3 runs, majority. No answer key exists for these
pages, so the judge checks every claim against the page image itself.

| Inputs | n | explain | ask | retake | refuse | abstain | Right call | Explanations with a mistake |
|---|---|---|---|---|---|---|---|---|
| ela_real | 18 | 17 | 1 | 0 | 0 | 0 | 18/18 | 1/17 |

- Grade read from the page itself: 15/18 match the workbook's grade; the 3 misses are all off by one
  (two Grade 1 handwriting pages read as K, one Grade 2 spelling page read as Grade 1).
- Subject: 14/18 matched our label; the rest were read as "writing" for trace-and-copy pages, which is reasonable.
- Critic asked for a rewrite on 1 explanation (g1u1_p179); no abstentions.
- Judge scores on the 17 explanations: accuracy 5.0 on 16, 4.33 on 1; age fit 5.0 on all 17.
- Time per explanation: median 30 s, 3 model calls.

## Question it asked

- ela_ckla_g1u1_p224 (a page with a story question and a separate list of noun phrases): asked the parent which
  part the child is working on before explaining.

## Mistakes

- ela_ckla_g1u1_p185 (handwriting, double-letter spellings): the judge flagged the starting dots in the
  letter-formation steps as slightly imprecise; the words and spellings were right.

## Sources and licence

- Kindergarten Unit 7 workbook: https://rachel.core2learn.org/modules/en-coreknowledge/Content/GK_U7_WB_web.pdf
- Grade 1 Unit 1 workbook: https://www.coreknowledge.org/free-resource/ckla-unit-1-grade-1-skills/
- Grade 2 Unit 2 workbook: https://rachel.core2learn.org/modules/en-coreknowledge/Content/G2_U2_WB_web.pdf

Core Knowledge Foundation, CC BY-NC-SA 3.0 (licence text checked in each PDF). Amplify CKLA 2nd edition
workbooks were excluded: they are "All Rights Reserved".
