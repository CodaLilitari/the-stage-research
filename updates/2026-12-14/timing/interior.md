# What if the same 16 readings measured the middle?

**On fresh simulations with a changed conversion, 16 readings at full scale recovered 0 of 1,800 delays. Four readings at each of four interior levels recovered 1,800 of 1,800.** Using the previous calibration on the second transition took that score back to zero. The experiment holds the number of readings fixed while changing the information available and the estimation method. It does not establish that the alternatives cost the same to perform on a real instrument.

[Plan](interior-plan.md) · [Script](interior.py) · [All 63 score rows](interior.csv) · [Earlier direction test](levels.md)

## Why the ends miss the problem

Two instruments can agree at 0% and 100% while disagreeing everywhere in between. Consider a logistic signal with a 70-second 20–80% transition. Write its value as p and its signed rate as k = ±log(16)/70 per second. The static conversion

    q = p / (p + (1 − p) exp(k))

produces exactly the value the instrument would have read one second earlier, at every timestamp. This follows by substituting the logistic function for p. The conversion preserves both endpoints. At the midpoint the change is about 0.99 percentage points, with opposite signs on the rise and fall. If that conversion can change with direction, even a full trace can mimic a clock shift. The script checks the identity for both signs. This example is separate from the power conversions below.

## A direct measurement in the model

At a known input x, let the other instrument’s independent static reference be q. If the same strictly increasing mapping applies during the transition, the time B reaches q minus the time A reaches x estimates their relative delay. A separate q for each transition lets those mappings differ. This requires an external way of setting x accurately. Merely reading the two channels simultaneously during the unknown event would assume the answer.

We compared three uses of 16 simulated reference readings **per transition**, hence 32 per rise/fall pair for each strategy. All three use the same random errors, grouped differently for the four levels. The first method averaged all 16 at full scale and applied the rise/fall method. The second averaged 16 at 50%. The third averaged four readings at each of 30%, 45%, 55% and 70%. The last two methods average the crossing-time differences equally across levels and transitions. All see the same noisy 55-second logistic rise and 70-second Gompertz fall. Channel B has separate gains in the range 0.98–1.02. The direct methods see only readings and reference values. They receive no true gain, conversion exponent or time shift.

| Simulated condition | Full scale | Midpoint | Four levels | Four levels by offset, −1 / 0 / +1 s |
|---|---:|---:|---:|---:|
| Same power of 1.35 | 1,800 | 1,777 | 1,800 | 600 / 600 / 600 |
| Power changes from 1.35 to 1.45, current references | 0 | 1,777 | 1,800 | 600 / 600 / 600 |
| Same traces, stale power on the second reference | 0 | 0 | 0 | 0 / 0 / 0 |
| Powers independently uniform from 1.1 to 1.7 | 152 | 1,777 | 1,800 | 600 / 600 / 600 |
| Random powers, higher noise | 154 | 1,213 | 1,567 | 534 / 522 / 511 |
| Random powers, interior levels high by 0.005 in both directions | 152 | 1,743 | 1,796 | 598 / 599 / 599 |
| Random powers, levels high by 0.005 rising and low by 0.005 falling | 152 | 38 | 0 | 0 / 0 / 0 |

Cells count estimates within ±0.25 s out of 1,800, split into 600 at each offset. The target is at least 570 per offset. A missing estimate counts as a miss. Conditions share draws. Noise SD is 0.002 of full scale, increased to 0.005 in the higher-noise row. The full-scale method can abstain within a bounded search. The direct methods returned every estimate. The reference-setting errors in the last two rows affect only the interior methods.

## A good average can hide two bad measurements

After checking the paired scores, we [rescored each direction separately](interior_directions.csv) from the same estimates. With four current reference levels and the changed power, 1,799 of 1,800 rises and 1,773 of 1,800 falls passed. But the shared positive setting error of 0.005 produced the following result.

| Four-level estimate | Hits out of 1,800 | Mean signed error |
|---|---:|---:|
| Rise alone | 27 | +0.433 s |
| Fall alone | 4 | −0.550 s |
| Average of the pair | 1,796 | −0.059 s |

The same level error moves the two crossing times in opposite directions. Averaging concealed both errors. A paired score alone is insufficient for deciding whether we can trust either transition.

## The part that still needs proof

With opposite reference errors, the two timing errors add. In the 600 cases with aligned clocks, a half-percentage-point error in opposite directions created a mean apparent delay of **+0.499 s** for the four-level method. With stale calibration the corresponding mean error was **−1.282 s**. Repeated readings cannot average away a shared bias. The higher-noise case also missed the target.

The next discriminating evidence is an independent record of input level and time in both directions. Verify that interior references remain valid during the transition, including their uncertainty, and score both directions separately before using a paired estimate. These results concern simulated instruments. They establish no oxygen delivery rate or clinical performance.

Run `python -B interior.py` with NumPy from this directory. The embedded checks cover the one-second identity, known shifts, missing crossings and equality of the underlying changed and stale traces.
