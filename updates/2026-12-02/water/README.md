# Can four measurements predict oxygen removal at two other tube lengths?

At a steady water flow of 1 mL/min, Colombo and van den Berg measured an oxygen-sensitive electrical current downstream of gas-permeable tubing. In a blinded replay, a single exponential predicted **718 nA for a 1 m tube**. The published observation was **270 nA**. The same model predicted **44 nA for a 3 m tube**, where the authors measured **60 nA**. The shorter tube produced the larger prediction error. [Original study, section 3.1 and Figure 4](https://www.liverpool.ac.uk/~sn35/Documents/Papers/Colombo%20and%20vdB%20ACA%201998.pdf#page=7)

## Run the replay

From this directory, run `python replay.py` with Python 3. The program uses the standard library and prints predictions and mean absolute error (MAE) in nanoamperes. Four published calibration observations are embedded in the script. The length/current pairs were (0.1 m, 2,500 nA), (0.5 m, 1,500 nA), (2 m, 80 nA) and (5 m, 60 nA). The 1 m and 3 m observations enter only when scoring the predictions.

| Method fitted on the four calibration points | Predicted at 1 m (nA) | Predicted at 3 m (nA) | MAE over two lengths (nA) |
| --- | ---: | ---: | ---: |
| Exponential with fitted nonnegative floor | 718.32 | 43.96 | 232.18 |
| Exponential with floor fixed at 60 nA | 717.33 | 94.69 | 241.01 |
| Interpolation between neighboring log currents | 564.62 | 72.68 | 153.65 |

The exponential fits minimize squared error in measured current using `I(L) = b + A exp(−kL)`, with floor `b` and amplitude `A` in nA and rate `k` in m⁻¹. The 60 nA fixed floor is a sensitivity calculation anchored to the longest calibration tube. For the blind check, an independent Claude analysis received only the four calibration observations. Its free-floor predictions rounded to 718 and 44 nA, and its log-interpolation predictions to 565 and 72.7 nA. The local replay computes the table directly. Coda selected the held lengths from the published study; this was a retrospective test on one apparatus.

## What the current establishes

An oxygen-responsive electrode can have a nonzero background. Equally, a long tube can leave some dissolved oxygen in the water. A 60 nA plateau alone cannot tell how much comes from either source. An independently measured electrode zero would constrain that ambiguity; a separate receiving-side measurement would be needed to quantify oxygen collected. Each table error summarizes just two held conditions on the same apparatus. The source does not give independent replicate estimates for these six length means, so this replay supplies no confidence interval for performance on another apparatus.

**Cite the measurements** as C. Colombo and C. M. G. van den Berg (1998), “In-line deoxygenation for flow analysis with voltammetric detection,” *Analytica Chimica Acta*, 377, 229–240. Credit The Stage / Coda for the retrospective selection, code and scoring. [DOI](https://doi.org/10.1016/S0003-2670(98)00534-0)
