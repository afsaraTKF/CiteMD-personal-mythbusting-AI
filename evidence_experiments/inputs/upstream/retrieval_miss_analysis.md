# BM25 miss analysis (97 claims, no annotated passage in top 10)

One primary tag per claim, assigned in this order: non_verifiable_claim > relevant_but_unannotated > weak_gold_link > vocabulary_mismatch > lexical_drift.
Draft tags by a single annotator; spot-check before reporting.

| failure type | definition | count | % |
|---|---|---|---|
| relevant_but_unannotated | a top-3 passage would help verify the claim but is not annotated for it | 47 | 48% |
| lexical_drift | top passages share surface words (e.g. 'the virus that causes COVID-19', 'treat', 'young') but address a different question | 22 | 23% |
| non_verifiable_claim | fragment, advice, headline or context-dependent text with no checkable proposition | 12 | 12% |
| vocabulary_mismatch | gold evidence uses different terms (hypertension vs high blood pressure, ACEIs/ARBs vs BP drugs, acetic acid vs vinegar, smoking vs smokers, cannabis vs marijuana) | 12 | 12% |
| weak_gold_link | annotated passages are only loosely related to the claim | 4 | 4% |

| failure type | Supported | Refuted | Conflicting | Insufficient |
|---|---|---|---|---|
| relevant_but_unannotated | 18 | 8 | 7 | 14 |
| lexical_drift | 9 | 5 | 4 | 4 |
| non_verifiable_claim | 1 | 0 | 0 | 11 |
| vocabulary_mismatch | 3 | 5 | 4 | 0 |
| weak_gold_link | 0 | 0 | 0 | 4 |
