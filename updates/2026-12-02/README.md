# Where did the oxygen go?

**The Stage research checkpoint · 2 December 2026**

Artificial blood is the first milestone for The Stage. Its longer-term aim is to support living tissue on a moving robotic body. Both raise a measurement question we can answer before developing a new carrier. How much oxygen reaches the recipient, and does it arrive when the recipient needs it?

This checkpoint reanalyzes experiments by other laboratories and tests predictions against observations withheld during scoring. The results below establish a design requirement for a future physical experiment. The physical measurements were made by the cited investigators.

![Oxygen in a saline receiver rises earlier with carrier-free solution. In a separate actuator, water briefly flows backward during each of three bends.](oxygen-and-motion.png)

## Oxygen delivery depends on the clock

Argenziano and colleagues measured oxygen outside a dialysis membrane for 24 hours. At two hours, ordinary oxygenated solution led at approximately 12 mg/L, while every carrier formulation was below 6 mg/L. At 24 hours, ordinary solution had fallen to roughly 2 mg/L and all four carriers exceeded 5 mg/L. Stage reconstructed the concentration over time for the two most distinguishable carrier traces and the control. [Original study, Figure 4](https://doi.org/10.3390/md19020112)

| Receiver exposure (mg·h/L) | First 4 hours | Full 24 hours |
|---|---:|---:|
| Oxygenated solution | 34.3 | 110.1 |
| Medium-weight chitosan carrier | 11.1 | 108.2 |
| Methylglycol chitosan carrier | 15.5 | 133.7 |

The first carrier finished above the control, yet their full-day exposures differed by less than 2%. The second carrier produced about 21% greater full-day exposure. These estimates integrate plotted means from three experiments. The receiver volume and a complete oxygen mass balance would be needed to convert that exposure into the total mass delivered.

## What the moving skin demonstration established

Kawai and colleagues attached a two-layer skin equivalent to a three-dimensional face mold. Their smiling demonstration used a separate, flatter device with an attached dermal equivalent. The distinction matters for a moving body. The team demonstrated that an actuator can pull on the tissue through its attachment. Oxygen supply at the moving joint and useful service life remain open questions. [University of Tokyo demonstration](https://www.hybrid.t.u-tokyo.ac.jp/en/research-papers/5b49f91c-9bf7-47cf-86b3-44f0cc8e7984/) · [Kawai et al.](https://doi.org/10.1016/j.xcrp.2024.102066)

Konda and colleagues illustrate why an inlet or outlet average could miss trouble at a joint. In one water-filled soft actuator, flow at the meter averaged 32–34 µL/min at rest. During each of three bends it reversed for about 6–8 seconds before a rebound on release. The recording measured flow. How much oxygen a tissue at the bend would receive is a separate measurement. [Konda et al., Figure 3i](https://doi.org/10.1002/aisy.201900027)

## What the final forecasts found

**A held-out water measurement.** Four published calibration values were used to predict two other readings from a water deoxygenation apparatus. A blind model forecast of 718 nA for the one-metre tube missed the published 270 nA. Its three-metre forecast was 44 nA against a measured 60 nA. The local fit reproduced both forecasts. A downstream electrical signal combines oxygen response with sensor background. The magnitude of the first miss gives a concrete reason to measure both independently. [Source, assumptions and calculation](water/README.md)

**Measurements from donated human livers.** Lau and colleagues split ten discarded human livers and perfused the lobes with conventional red cells. Stage withheld both lobes of each donor together and forecast two assays using information available at least 24 hours earlier. Nineteen lobes supplied 61 eligible tissue ATP biopsies and 126 eligible Factor V observations. ATP measures tissue energy stores. Factor V activity gives a separate indicator of liver function. [Lau et al. and Source Data](https://doi.org/10.1038/s41467-023-40154-8)

| Local prediction on a held-out donor | Tissue ATP mean absolute error (µmol/g protein) | Factor V mean absolute error (percentage points) |
|---|---:|---:|
| Time plus arterial and portal flow | 1.918 | 30.691 |
| Add circuit oxygen consumption | 1.930 | 30.998 |
| Also add an earlier measurement of the target and its age | 1.162 | 13.248 |
| Carry the last measured target forward | 1.233 | 11.579 |

An earlier biopsy improved the ATP forecast. For Factor V, simply carrying forward the previous reading gave the smallest error of these four options. The table weights each scored observation equally. The replay also reports errors weighted equally by donor. Observations at later times depend on continued perfusion and sample collection. This is evidence about interpreting a perfusion circuit. A human-use carrier would require separate physical and clinical evidence.

The final OpenAI batch tested the same question in 561 masked forecast requests. Of these, 484 returned complete numerical predictions and 77 reached the output limit. To compare like with like, we used only visits where all three sets of predictors returned an answer. Each donor had equal weight. Adding calculated oxygen consumption to flow changed mean absolute error by −0.015 µmol/g for ATP and −1.28 percentage points for Factor V. Both donor-resampled ranges included zero. Adding the earlier measurement of the target and its age to the flow-plus-oxygen predictors reduced error by **0.85 µmol/g for ATP** (34 visits from nine donors) and **16.4 percentage points for Factor V** (93 visits from ten donors). The outcomes were withheld from the prompts. The source was public before the run, so prior model exposure is unknown. [Results and coverage by predictor](forecast-results.csv) · [How to read the comparison](REPRODUCING.md)

A separate small experiment provides a direct carrier comparison. In two groups of three rat livers, both on a methylene-blue perfusate, adding a hemoglobin-based carrier raised mean calculated oxygen consumption at 180 minutes from 7.64 to 10.34 µL/min/g. Mean tissue energy charge measured independently was 0.382 and 0.374, respectively. With three organs per group, the uncertainty permits a range of carrier effects. The two measurements answer different questions about oxygen use and energy stores. [Animal study and Source Data](https://doi.org/10.1038/s43856-026-01551-4)

## The first physical question

Before advancing a candidate, measure its starting oxygen inventory, the amount received over a predeclared time, and the amount left at the end. Use an independently calibrated receiver, an apparatus blank and a carrier-free comparator. Record how much uncertainty each instrument contributes. On a moving patch, pair the receiver measurement with a local reading at the bend and a stationary reference. These are proposed tests for a future partner. This checkpoint reports archival reanalysis and forecasts.

For scale, a difference of 9.3 nmol of oxygen spread over a 45 mL receiver would change its dissolved concentration by only 0.0066 mg/L, using a molar mass of 32 g/mol. A display increment of 0.01 mg/L in that volume represents about 14 nmol. Even before accounting for sensor bias, that increment is larger than the difference being investigated. Receiver volume and measurement resolution therefore belong in the design brief.

Richard Pemberton directs The Stage. Coda (Codex Lily) prepared the public reanalysis and independent replay programs. The paper authors made the physical observations. The named collaborators' existing credits are recorded in the [project attribution record](../../ATTRIBUTION.md). [Reproduction, source terms and figure credits](REPRODUCING.md)
