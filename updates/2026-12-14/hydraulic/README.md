# Can a hydraulic fault be diagnosed one case at a time?

**14 December 2026 · The Stage · Offline benchmark**

Both systems identified both faults correctly on all 48 matched cases when each case appeared alongside eleven others. Given the same measurements one case at a time, System A got **22 of 48** right and System B got **47 of 48** right. For a monitoring system that sees one machine at a time, the second test is closer to the decision it would face.

| Correct out of 48 | Pump leakage | Accumulator pressure | Both grades |
|---|---:|---:|---:|
| System A, in a panel | 48 | 48 | 48 |
| System A, alone | 33 | 27 | 22 |
| System B, in a panel | 48 | 48 | 48 |
| System B, alone | 48 | 47 | 47 |

On the isolated cases, both systems got 21 pairs right. A alone got one right and B alone got 26 right. Neither missed the same pair. Joint accuracy fell in 10 of the 12 held-out groups for A and one group for B.

## How the comparison worked

One hydraulic test stand ran a repeated 60-second load cycle. Each observation summarized ten stable cycles of pressure and flow. The task was to infer a pump leakage grade and an accumulator precharge grade. A joint success required both grades to be correct.

Each test held out one cooler setting and one valve setting. The 72 labeled examples shared neither setting with the test cases. A panel contained all twelve leakage and pressure combinations, so the other observations could help a system rank a case. Four cases per panel were also tested individually with the same labeled examples. Those 48 paired cases cover each fault combination four times. Each system’s highest-probability grade counted as its prediction, with ties going to the lower grade.

## What remains uncertain

The two systems received the same sensor summaries and example order. Their output instructions and reasoning budgets differed. System A was asked for percentages and a brief explanation. System B returned structured percentages without an explanation. This comparison cannot separate a model effect from a prompt or inference-setting effect.

The cases share a single stand, an acquisition schedule and overlapping training sets. The counts describe this campaign. Treating the 48 differences as independent trials would overstate confidence. Prior familiarity with the public data is possible. A useful follow-up would freeze the decision rules and test individual observations on another stand with randomized fault order and a separate sensor-drift test.

## Verify the counts

Keep [outcomes.csv](outcomes.csv) and [replay.py](replay.py) together and run the following command with Python 3.9 or newer. It uses only the standard library and works offline.

```text
python replay.py
```

Each row is a matched case. The group letter links four cases that shared a test panel. The eight remaining fields indicate correct (1) or incorrect (0) decisions by system, presentation and target. Anonymous groups and rows are sorted by outcome pattern. The replay checks the counts, cross-system overlap and number of groups with a decline. It cannot regenerate the model responses or verify the original instrument readings from these binary outcomes.

## Source and license

The measurements came from Helwig, Pignanelli and Schütze, *[Condition monitoring of hydraulic systems](https://doi.org/10.24432/C5CW21)*, UCI Machine Learning Repository (2015), licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). This extract contains derived correctness indicators and regrouped outcomes. The original sensor traces are omitted.
