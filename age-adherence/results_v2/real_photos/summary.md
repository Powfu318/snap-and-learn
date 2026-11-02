# Real phone photos through the whole lane (gemini-4-argon, judge gemini-4-argon, 3 judge runs, majority rule)

| Shooting | Photos | Pages with a mistake | False sums | Accuracy (1-5) | Age fit (1-5) | K-2 rule pass |
|---|---|---|---|---|---|---|
| normal | 10 | 1 | 0 | 4.70 | 5.00 | 10/10 |
| casual | 10 | 1 | 0 | 4.67 | 5.00 | 10/10 |
| poor | 10 | 1 | 0 | 4.90 | 5.00 | 9/10 |

## Would the retake check have stopped the mistakes?

- Poor photos with a mistake: 1 / 10
- Cut-off 100 asks for a retake on 6; of those, 0 had a mistake (stopped before the model call).
- It lets 4 through; of those, 1 had a mistake.
- Old cut-off 12 asks for a retake on 0.

## Mistakes the judge flagged

- normal e16 (sharpness 499): Miscounts the first basket as having 4 apples and 3 bananas (7 fruits total) instead of 3 oranges/apples and 2 bananas (5 fruits total).; States the first basket has 4 apples and 3 bananas (7 fruits), when it actually has 3 oranges and 2 bananas (5 fruits).; States the first basket has 4 apples and 
- casual e14 (sharpness 701): In problem 2, the second plate has 6 oranges and 2 lemons, not 5 oranges and 2 lemons.; In problem 2, states the second plate has 5 oranges and 2 lemons, when it actually has 6 oranges and 2 lemons.
- poor e01 (sharpness 141): Misidentifies the raspberries and strawberries as cherries and tomatoes.

## Reading the result

- Gemini 4 Argon reads even poor real photos well: 1 page with a mistake in each shooting style, 0 false sums in all 30.
- The mistakes are not caused by blur: normal e16 and casual e14 miscount fruit on sharp photos (sharpness 499 and 701);
  poor e01 calls raspberries cherries (also flagged as a minor point on the casual photo).
- The retake cut-off of 100 would have asked for 6 retakes, none of which had a mistake. With this model it costs parents
  extra photos without preventing errors, so it should become a soft warning ("looks blurry, retake for best results")
  or a much lower hard limit; the simulated photos (sharpness 2-7) are where a hard stop still matters.
- Caveats: one phone, 10 pages, Gemini judging Gemini. Token use of the first pass was not kept (usage.json was overwritten
  by the re-score of poor e14/e16 after their photo labels were found swapped and fixed).
