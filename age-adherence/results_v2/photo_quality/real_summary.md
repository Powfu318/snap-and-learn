# Real phone photos vs the retake check

10 printed EngageNY pages, one iPhone, 3 ways of shooting: normal, casual (tilted, lamp shadow), poor (motion blur, hand shadow). Sharpness = variance of Laplacian at 1000 px width.

| Level | Sharpness range | Retake at 12 (current) | Retake at 100 |
|---|---|---|---|
| normal | 445–1455 | 0/10 | 0/10 |
| casual | 131–886 | 0/10 | 0/10 |
| poor | 43–333 | 0/10 | 6/10 |

Simulated photos (last week): clean 679–2918, typical 19–86, poor 2.1–7.3.

## Findings
- The cut-off of 12 was set on simulated photos and catches 0/10 real poor photos. Real blur is much milder than the simulation, but still makes text unreadable (e24, e20).
- A cut-off of 100 asks for a retake on 6/10 real poor photos (e03, e16, e19, e20, e24, e25) and on 0/20 normal or casual photos. The 4 poor photos it lets through (e01, e05, e12, e14) are picture pages that stay countable.
- Absolute sharpness is not comparable between simulated renders and phone photos (simulated 'typical' scored 19–86 yet the model read them fine), so the threshold must be calibrated on real phone photos.
- Shadows: lighting_spread is 28–44 for normal photos and 57–121 for most casual and poor ones; it separates lit from shadowed but not readable from unreadable.

Caveat: 30 photos, one phone, one person, and 100 was chosen on these same photos. Next: model output on these 30 photos, then a held-out set from a teammate's phone.

## Update (Nov 2): what the model does with these photos

Gemini 4 Argon on all 30 photos (results_v2/real_photos): 1 page with a mistake per shooting style and 0 false sums;
none of the 6 photos below 100 had a mistake. So 100 is now a soft warning, and the hard retake stays at 12.
Label fix: poor e14 and e16 had been swapped when saved; corrected here and in real_items.csv.
