# A rise and a fall can expose a clock shift

**The direction of the second transition mattered more than its speed in these simulations.** At equal 70-second widths, two rises recovered 330 of 1,800 planted delays to within a quarter second. A rise and a fall recovered all 1,800. Changing the conversion on the second transition defeated both approaches. This gives us a specific failure to look for when comparing real instruments.

[Study overview](README.md) · [First plan](levels-plan.md) · [Follow-up plan](opposite-plan.md) · [Scores by direction](levels.csv) · [Paired scores](opposite.csv)

## Why direction helps

Suppose two instruments A and B see one transition on each of two runs. On run j the noiseless signals satisfy Bⱼ(t) = F(Aⱼ(t − d)). The delay d and the strictly increasing conversion F stay the same across runs. The transitions can have different shapes. At a chosen B level q let Tⱼ(q) be the time B crosses that level. Then Aⱼ(Tⱼ(q) − d) must equal the same value F⁻¹(q) in both runs.

Try a delay h and subtract the second run’s A value from the first, each read at its own crossing time minus h. If both runs rise at similar speeds, the values can move together as h changes. Their difference barely moves. If the first rises and the second falls, increasing h makes the first value smaller and the second larger. The difference decreases strictly wherever both signals are strictly monotone. It has a unique zero at the true delay in this noiseless model.

The implementation averages this difference at 21 levels from 30% to 70% of full scale. It searches −2 to +2 seconds at 0.01 s steps and linearly interpolates a unique crossing, rejecting missing or multiple solutions. Each trace has 1 Hz samples with a random starting phase. We use a centered three-point mean and interpolate between readings. The estimate requires future samples. Its numerical resolution does not establish the accuracy of a physical clock.

## The baseline estimate

On each run, fit a line to the log-odds of unsmoothed samples between 20% and 80%, separately for A and B. On falls, use one minus the signal. Let Δ be the difference in fitted midpoint times, B minus A, and τ be the reciprocal of the fitted A slope. The baseline is the intercept of the line through the two points (τ, Δ). When A is logistic and B differs by a fixed log-odds displacement b and delay d, Δ = d + bτ. The intercept then recovers d in the noiseless case. This baseline is deliberately tested beyond its assumed shape. Level matching also changes the smoothing and search rule, so differences cannot be attributed to shape alone.

## First test with two rises or two falls

We first tested two separate directions, with 300 cases per direction at each of −1, 0 and +1 seconds. With two logistic ramps and stable gain the earlier [logit fit](#the-baseline-estimate) and the level method both scored 1,800/1,800. We then gave the faster ramp a logistic shape, the slower one a Gompertz shape and the output a power conversion. The level method was given neither equation. In the gain-change cases, before adding noise the output of each ramp was multiplied by an independent factor between 0.98 and 1.02. The reference condition divided each trace by the mean of 16 independent noisy readings of its factor.

| Mixed shapes at 25 and 70 seconds | Logit fit | Level matching |
|---|---:|---:|
| Stable gains | 1,419 | 1,800 |
| Gains changed, no reference | 629 | 754 |
| Same changes with references | 1,427 | 1,800 |
| With references, higher noise | 1,308 | 1,682 |
| With references, changed power | 0 | 0 |

Each cell is the number within ±0.25 s out of 1,800, with abstentions counted as failures. The logit fit uses unsmoothed samples. On the referenced mixed ramps it succeeded on all 900 rises and 527 of 900 falls. With narrower speed separation at 55 and 70 s, the level method fell to 1,029 hits. This prompted the second test.

## Paired follow-up on fresh simulations

For each condition we compared two rises with a rise and a fall using the same nuisance variables, sample times and errors. The falling signal reverses the **input level** before conversion. It need not retrace the first rise backwards in time. Durations refer to the reference channel’s 20–80% span. There are 600 events at each offset, shared across rows. The target is at least 570 hits in each of three groups.

| Condition | Two rises, hits of 1,800 | Rise and fall, hits of 1,800 | Rise and fall by offset, −1 / 0 / +1 s |
|---|---:|---:|---:|
| 25 and 70 s, referenced | 1,800 | 1,800 | 600 / 600 / 600 |
| 55 and 70 s, referenced | 1,312 | 1,800 | 600 / 600 / 600 |
| 70 and 70 s, referenced | 330 | 1,800 | 600 / 600 / 600 |
| 55 and 70 s, referenced, higher noise | 621 | 1,792 | 598 / 597 / 597 |
| 55 and 70 s, reference removed | 152 | 918 | 297 / 305 / 316 |
| 55 and 70 s, referenced, changed conversion | 0 | 0 | 0 / 0 / 0 |

Noise SD was 0.002 of full scale or 0.005 for the higher-noise test. With high noise the paired directions met the target at each offset. The reference-free and changed-conversion conditions missed every group target.

## A wrong answer that looks plausible

Changing the power from 1.35 to 1.45 on the second run leaves both endpoint values fixed. A full-scale reference cannot detect that change. In the rise/fall test the method rejected 150 cases and returned 1,650 wrong estimates. In the 600 cases where the clocks actually agreed it returned all 600 estimates, with a mean absolute error of 0.979 seconds. A unique zero of the average difference does not guarantee agreement at each level.

The useful next check is to measure whether the conversion at intermediate levels holds across directions and speeds against a separate time reference. Keep the upward and downward errors visible. An instrument with hysteresis, different transport paths or response dynamics may violate the common-conversion assumption. These simulations test the estimator under chosen assumptions. They do not resolve the speed of any real oxygen sensor.

The [equal-count calibration comparison](interior.md) tests a possible remedy using the same number of readings spread over four interior levels. It also tests the consequences of using a stale calibration.

## Reproduce

Run `python -B levels.py` and `python -B opposite.py` in this directory with NumPy. The scripts run embedded checks and regenerate [84 initial rows](levels.csv) and [36 follow-up rows](opposite.csv). The latter uses fresh seeds. Errors are absolute and measured on returned estimates. A separate offline check using direct crossings and a bracketing root solver reproduced the initial referenced mixed-shape count and the follow-up high-noise and changed-conversion counts. All inputs here are simulated. No API calls are required.
