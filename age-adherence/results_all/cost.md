| Step | Model | Calls | Input tokens / page | Output tokens / page | Est. USD / page |
|---|---|---|---|---|---|
| generate_B0 | claude-haiku-4-5 | 56 | 1258 | 342 | 0.0030 |
| generate_B1 | claude-haiku-4-5 | 56 | 1267 | 304 | 0.0028 |
| generate_S | claude-haiku-4-5 | 56 | 2005 | 402 | 0.0040 |
| generate_SL | claude-haiku-4-5 | 64 | 3561 | 513 | 0.0061 |
| SL_fact_check | claude-sonnet-5-5 | 120 | 4018 | 431 | 0.0185 |
| judge | claude-sonnet-5-5 | 93 | 8429 | 1699 | 0.0508 |

Structured prompt (S): $0.0040 per explanation. Structured + loop (SL, includes S and the fact checks): $0.0287 per explanation.
