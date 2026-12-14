# Does station order reveal a drifting oxygen sensor?

We tested forecasts against 90 archived seawater bottle comparisons on ten cruise legs. Each leg contributed three previously unused later stations and three depths per station. We gave the forecaster 24 earlier comparisons and either included or withheld the station’s relative position in the cruise. A second pass imposed a linear disturbance on the sensor readings. No measurements were made for this study.

| Mean absolute error in µmol/kg | Archived | Added drift |
|---|---:|---:|
| Leave the sensor unchanged | **1.013** | 2.472 |
| Model with station progress hidden | 1.113 | 3.922 |
| Same model with progress available | 1.112 | 1.431 |
| Straight line on progress | 1.330 | **1.331** |
| Model with reference positions reassigned | 1.083 | 4.090 |

Providing station progress improved the GPT-6.3 Astra estimate on all ten legs with imposed drift. On archived measurements it helped five and hurt five. The simple line is particularly suited to the artificial linear error. An apparent improvement on planted drift does not justify changing the original measurements.

As a control we kept every target position accurate but reassigned the station positions of the earlier examples. Correct positions beat those false labels on all ten legs under imposed drift and on only three of ten in the archive. This added 180 forecasts for the same observations. A reference label is useful when it tracks the source of error. Its presence alone does not establish a physical drift.

## Scope and scoring

The first 360 requests cover two presentations of two versions of 90 observations. We predicted bottle oxygen minus sensor oxygen and scored the absolute difference from the measured residual. Each leg receives equal weight. Each reference set was presented in scrambled order. Progress was the station rank divided by the final eligible rank, which requires knowing the number of stations. It is a proxy for position in the cruise. The simulated error combined a signed 3 µmol/kg offset with an independently signed term of 8 times (progress minus 0.5) µmol/kg. Both signs were constant within a leg. A straight line was fitted to the 24 reference residuals against their progress values.

These ten legs came from three vessel codes absent from the initial eighteen-leg comparison. The archive is retrospective and quality screened. Published sensor values may already reflect reference measurements. A cruise is a different environment from an oxygen receiver in a laboratory. This table includes every leg of the matched comparison and the reassigned-label control. A smaller check that changes row order without changing labels is a separate exploratory analysis.

Run `python -B replay.py` in this directory. The [replay](replay.py) checks means and counts from [aggregate per-leg errors](comparison.csv). It does not repeat forecasts. The columns raw, masked, timed, least_squares and reordered follow the five table rows in order.

## Sources

Participating cruise teams and CCHDO Hydrographic Data Office, [CCHDO Hydrographic Data Archive](https://doi.org/10.6075/J0CCHBHY), version 2026-12-01, UC San Diego Library Digital Collections. The broader comparison also used Viviane V. Menezes and Heather H. Furey (2025), [Deep Madagascar Basin Experiment, CTD and Discrete Bottle Hydrographic Data](https://doi.org/10.7942/C20T04), CCHDO, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The Stage selected and rounded quality-controlled observations, computed residuals and forecasts, and added artificial disturbances in the indicated comparison only. The original investigators have not endorsed these analyses.
