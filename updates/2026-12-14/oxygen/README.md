# The Stage · How long did the oxygen signal stay above both controls?

**Ten of ten curves peaked above both controls. Seven averaged above both from minute 5 to minute 10.** Eight had a larger area over 20 minutes. These are comparisons of published mean dissolved-oxygen readings in water. The comparison changes with the endpoint.

For example, TN6 peaked at 1.3064 mg/L, above the higher control’s 0.8470 mg/L. During minutes 5–10 its mean was 0.5197 mg/L, slightly below the control’s 0.5226 mg/L. These numbers describe signals in one study. They give no estimate of statistical significance for that small difference.

| Readout from the published mean curves | DI water | PFC-free | Above both |
|---|---:|---:|---:|
| 0–1 min average, mg/L | 0.4333 | 0.6010 | 10/10 |
| Peak, mg/L | 0.6200 | 0.8470 | 10/10 |
| 5–10 min average, mg/L | 0.3061 | 0.5226 | 7/10 |
| 10–20 min average, mg/L | 0.1167 | 0.3085 | 7/10 |
| 0–20 min average, mg/L | 0.2631 | 0.4662 | 8/10 |
| 0–20 min area, mg·s/L | 315.7750 | 559.4025 | 8/10 |

In the [derived table](windows.csv), these rows correspond to **early**, **peak**, **late**, **tail**, **full** and **total**. DI denotes deionized water. The PFC-free control contains no perfluorocarbon. The comparisons require strictly exceeding each control on the same metric. Peak times can differ. For each fixed time window we integrate by trapezoids with half weight at both boundaries and divide by its duration in seconds to get the average. The full average and the total area describe the same endpoint up to a constant factor.

## What three measurements can establish

The workbook reports a mean, standard deviation (SD) and count of three at each of 241 timestamps, five seconds apart. The 241 readings do not constitute 241 independent experimental replicates. The peak is the maximum of the reported mean curve. Individual peak times and the average of individual maxima cannot be recovered. If the same three equally weighted runs contribute throughout, averaging and trapezoidal integration commute. The trajectories and correlations needed to determine the SD of individual areas are unavailable.

A stronger question asks whether every recorded run’s area must exceed every control run’s area. Let A be the reported mean area and S the integral of the pointwise SDs, named **sd_integral** in the table, in mg·s/L. S is a bound component. It need not equal the SD of run areas.

For three residuals that sum to zero, a single residual of magnitude r forces the other two to contribute at least r²/2 to the sum of squares. The absolute residual at a given time is therefore at most k times the SD, with k = 2/√3 for divisor 2, or k = √2 for divisor 3. The trapezoid weights are positive. Each individual area must lie between A − kS and A + kS under the triplicate assumption, with the following allowances for rounding.

* Allow half a unit at the observed decimal precision, using 0.005 mg/L for DI water and BN2 means, 0.0000005 mg/L for other means and 0.0000005 mg/L for all SDs. Over 1,200 seconds those allowances contribute 6 or 0.0006 mg·s/L to each mean-area radius and 0.0006 mg·s/L to S. This sensitivity check makes no claim about instrument accuracy.
* Comparing the lower end for each series with the upper ends for both controls, **TN3, BN1 and BN2** pass even with the larger factor. TN8 also passes under divisor 2 alone. A bound that overlaps leaves the run comparison unresolved. These are conservative bounds on the recorded triplicates under stated assumptions, with no population confidence level.

The analysis is retrospective. The curves share a measurement setup. The five-second grid leaves faster changes unresolved, and every series still has a positive mean at 20 minutes. No tail is extrapolated. The area reflects concentration, mixing, residence and loss. It cannot establish transferred oxygen mass, tissue uptake, safety or human suitability.

## Source and reuse

Eric Lambert and Jelena M. Janjic, [Scientific Reports 11, 5569 (2021), Figure 4 and Table 3](https://doi.org/10.1038/s41598-021-84076-1), [Supplementary information 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC7946885.1/41598_2021_84076_MOESM3_ESM.xlsx). © The Author(s) 2021. The [archived article](https://pmc.ncbi.nlm.nih.gov/articles/PMC7946885/) states [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/), subject to its third-party material exceptions. This analysis retains the series labels, calculates peaks from the workbook and adds window averages, integrals and bounds. No workbook, raw traces, figures or article text are redistributed here. The TN7 workbook peak is 1.264553 mg/L, which rounds directly to 1.26. Table 3 prints 1.27. This comparison consistently uses the workbook.

## Offline checks

Run the [checker](windows.py) using Python 3.10 or later. It uses only the standard library. The first command verifies summary arithmetic, both control comparisons and the triplicate bounds from the included table. The optional second command recomputes all 84 numeric entries from a separate local copy of the linked workbook. Replace the filename with its location. Neither command connects to a service or writes data.

~~~sh
python -B windows.py
python -B windows.py --source 41598_2021_84076_MOESM3_ESM.xlsx
~~~

The source check expects worksheet **Raw DO compiled + controls_File**, range A1 through AK244, and SHA-256 digest **5ec6f7048de6ce95df821b711a44ee3de9c2f2e41f1c3a97986eddc1549d6a0a**. The script checks all timestamps and counts. It allows 0.000000051 in each reported unit when comparing to the seven-decimal table.
