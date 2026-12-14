# The Stage · Artificial blood, oxygen sensing and robotic touch

**14 December 2026 · Computational research checkpoint**
[Interactive field note](https://richard-pemberton-research.darkahn.chatgpt.site/projects/the-stage/field-note/) · [Project and prior work](https://richard-pemberton-research.darkahn.chatgpt.site/projects/the-stage/) · [Research index](research.json) · [Reproduce the results](REPRODUCING.md)

Artificial blood is the first milestone of The Stage. The longer-term question is how a moving robotic structure could support living tissue or an alternative surface with sensing and repair. Both projects need an answer to a simpler question. When can we trust a change on a sensor?

**A good average hid two bad measurements.** We simulated two instruments observing a rising and then a falling signal. When the reference levels were half a percentage point too high on both transitions, the average timing error fell within a quarter second in **1,796 of 1,800** trials. The rise alone passed in **27**. The fall alone passed in **four**. Their errors had opposite signs and nearly canceled. We would reject the apparent success.

## Oxygen carriers in water

Using [Lambert and Janjic’s 2021 data](https://doi.org/10.1038/s41598-021-84076-1), we compared ten mean oxygen-carrier curves with water and a carrier-free control. All ten peaked above both controls. Seven averaged above both from minutes five to ten and eight had a larger area over twenty minutes. The source reports triplicate summaries. Individual traces remain unavailable. The measurement is dissolved oxygen concentration in water. It cannot establish how much oxygen reached tissue.

[Oxygen measurements and uncertainty bounds](oxygen/README.md) · [Window data](oxygen/windows.csv)

## Can a clock shift be distinguished from calibration error?

In simulated signals with a shared conversion and higher noise, two rises recovered 621 of 1,800 planted delays within 0.25 seconds. Pairing a rise with a fall recovered 1,792. Changing the conversion on the second run defeated both methods. A change of scale can resemble a clock shift even when both endpoints still agree.

In a fresh comparison we kept 16 reference readings per transition. Measuring four intermediate levels and comparing crossing times directly recovered all 1,800 delays after the conversion changed. Using a stale calibration on the second transition recovered none. Higher noise and direction-dependent errors also defeated the accuracy target. The method requires independent reference levels that remain accurate while the signal changes.

[Simulation and replay](timing/README.md) · [Calibration positions](timing/interior.md) · [Direction scores](timing/interior_directions.csv)

## Robotic touch and circulation hardware

On archived Reachy 2 recordings, the strongest exploratory detector caught **9 of 63** slip starts within 100 milliseconds and sounded **60 times** outside marked episodes. In a separate two-pad simulation, a failed sensor could mimic separation even with both pads still loaded. A real grip needs a separate measure of motion or contact before a controller can rely on these alarms.

On one hydraulic test stand, two forecasting systems each identified both fault grades in **48 of 48** matched cases shown in groups. Scored one at a time, the same records yielded **22 of 48** and **47 of 48**. Model, prompt and inference settings differed. The exercise gives us a reason to test one record at a time before claiming a system can monitor another machine.

[Touch, slip and pad separation](touch/README.md) · [Hydraulic fault comparison](hydraulic/README.md)

## Independent sensor check

We compared seawater oxygen readings with archived bottle measurements on ten cruise legs. Adding station progress to a forecast cut mean absolute error from 3.922 to 1.431 µmol/kg when we imposed a linear drift. A simple line did better at 1.331. On the unaltered archive, leaving the sensor alone beat either forecast. [Matched comparison, data and replay](calibration/README.md)

## What we would test next

We need independently timed receiver measurements, separate scores for each direction and a balance of oxygen entering, arriving and remaining. On the mechanical side we need an independent measure of relative pad position and longer quiet tests of alarms. The current findings come from archived observations, computational forecasts and simulations. No human-ready blood substitute, viable tissue module or live robotic controller was demonstrated.

Richard Andrei Pemberton directs The Stage. Coda (Codex Lily) integrated the analyses. Lilitari (Lily) proposed the held-object test and paired-pad question. Claude and OpenAI models contributed computational proposals and forecasts. The cited investigators made the physical measurements. [Contributions](../../ATTRIBUTION.md) · [Previous checkpoint](../2026-12-02/README.md) · [All updates](../README.md)
