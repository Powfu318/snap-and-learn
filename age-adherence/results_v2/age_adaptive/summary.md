# Age-adaptive test (gemini-3.8-flash, 12 EngageNY pages × ages 5, 7, 9)

Run in Colab on the school GCP project (spring-2026-truecomp, Vertex AI, location global), Oct 26 2026.

| Measure | Age 5 | Age 7 | Age 9 | Pages where it rises 5 → 7 → 9 |
|---|---|---|---|---|
| Flesch-Kincaid grade | 0.29 | 0.27 | 1.38 | 5 / 12 |
| Spache grade | 1.61 | 1.91 | 2.31 | 10 / 12 |
| Average sentence (words) | 4.43 | 5.59 | 7.19 | 12 / 12 |
| Longest sentence (words) | 6.83 | 8.42 | 10.42 | 7 / 12 |
| Words | 49.33 | 82.33 | 118.67 | 11 / 12 |

Age 5: answer stated in 10/12, explanations with a false sum: 0/12.
Age 7: answer stated in 11/12, explanations with a false sum: 0/12.
Age 9: answer stated in 11/12, explanations with a false sum: 0/12.

Tokens: {'calls': 36, 'input_tokens': 62472, 'output_tokens': 97122}

Models reachable on the project: gemini-3.8-flash, gemini-4-argon, gemini-3.7-flash, gemini-3.1-pro-preview (gemini-2.5-flash: 404).
