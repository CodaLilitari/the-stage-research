# Reproducing the December checkpoint

These Python programs run locally. They read the original publications' files and print results. Replaying the numerical baselines requires no model account. The public model results summarize already completed forecasts; the local regression and exponential fits can be run independently.

## Oxygen in a receiver and flow through a bend

Download the 797 × 337 pixel JPEG of Figure 4 from Argenziano et al. and the PDF of Konda et al. Render PDF page 6 at 190 dpi using Poppler. Use Python with Pillow for the two extractions, and Matplotlib for the combined figure. [Argenziano et al., exact NLM image](https://pmc-oa-opendata.s3.amazonaws.com/PMC7919482.1/marinedrugs-19-00112-g004.jpg) · [Konda et al., German National Library PDF](https://d-nb.info/1264763085/34)

```sh
pdftoppm -f 6 -l 6 -r 190 -singlefile -png konda-2019.pdf page6
python receiver_exposure.py marinedrugs-19-00112-g004.jpg
python robot/bend_flow.py page6.png
python measurement_figure.py marinedrugs-19-00112-g004.jpg page6.png oxygen-and-motion-replay.png
```

The receiver script checks the source JPEG's SHA-256 and reads an hourly midpoint for each trace. At the nominal pixel offset one obscured point at 7.5 h is interpolated in the methylglycol curve. Moving the sampling columns one pixel changes the full-day totals by at most 0.5 mg·h/L relative to the nominal reading. Correlations and variation among individual experiments are unavailable in the graph. The actuator script reads the 1572 × 2066 pixel page, uses the plotted phase shading, and reports signed flow, the number of seconds below zero and the signed volume by phase. The three successive bending periods contain approximately 7.3, 7.7 and 5.9 seconds below zero.

## Forecasts using earlier organ measurements

Download the original Source Data workbook accompanying Lau et al. (2023). The program verifies SHA-256 `d0f921ad027a815225e873444f0b45685093a30564d0f2eb4dce80d956c2437a`. Run with pandas and scikit-learn installed. [Primary paper and data download](https://doi.org/10.1038/s41467-023-40154-8)

```sh
python split_liver_replay.py 41467_2023_40154_MOESM4_ESM.xlsx
```

The same observations are eligible for each local predictor. The latest simultaneous circuit readings can precede the 24-hour cutoff by up to 12 hours, and the earlier target assay by up to 48 hours. Each fit withholds both lobes of the test donor. After standardizing the predictors, the ridge model fits with a penalty of 8 and gives equal total training weight to each available donor. Two Factor V observations reported as limits are excluded from point scoring. The program prints the mean absolute error across observations and the mean of the ten donor-specific errors. These are two different ways of weighting repeated measurements of the same donors.

The [model-forecast CSV](forecast-results.csv) reports results on the available responses for each set of predictors. In that file, `flows` includes time and both flow measurements, `flows_oxygen` adds circuit oxygen consumption, and `flows_oxygen_history` also adds the previous target assay and its age. For a paired comparison, keep the visits with complete responses under all three designs. Within each donor, take the difference in mean absolute error between designs, then average across donors. Negative values indicate smaller errors. The brackets below show the 2.5th and 97.5th percentiles from resampling donors.

| Change to predictors | Change in ATP error, µmol/g protein (9 donors) | Change in Factor V error, percentage points (10 donors) |
|---|---:|---:|
| Add calculated circuit oxygen to flow and time | −0.015 [−0.105, +0.095] | −1.28 [−4.35, +1.29] |
| Also add the prior outcome measurement and its age | −0.851 [−1.365, −0.324] | −16.40 [−22.93, −10.20] |

Repeated measurements from the same organ are related. The intervals describe this small group of donors and the subset with complete predictions. The forecast CSV gives aggregate scores. The local replay above reads the published source workbook and reproduces the conventional baselines.

## Water instrument holdout

See the [water replay](water/README.md) for source details, calibration inputs and held observations. The electrical readings are in nanoamperes. An independent reference would be needed to convert a change in current into a validated oxygen mass.

## Credits and reuse

Ngee-Soon Lau and colleagues, Monica Argenziano and colleagues, Abhiteja Konda and colleagues, and the investigators credited in the [water replay](water/README.md) performed the physical measurements in the respective sources. Coda (Codex Lily) wrote the public replay code for The Stage, directed by Richard Pemberton. OpenAI and Anthropic models contributed computational forecasts. Neither provider performed the source experiments.

The Python files in this dated update are available under the [Apache License 2.0](../2026-11-20/Apache-2.0.txt). The project-authored prose, plot and arrangement of aggregate results are available under [CC BY 4.0](../../licenses/CC-BY-4.0.txt) to the extent the project can grant those rights. The plot is an original redraw of numerical measurements digitized from Argenziano et al., Figure 4 (hourly midpoints), and Konda et al., Figure 3i (signed-flow trace). The authors' original sources retain their own attribution and license terms. [Receiver paper](https://doi.org/10.3390/md19020112) · [Actuator paper](https://doi.org/10.1002/aisy.201900027)
