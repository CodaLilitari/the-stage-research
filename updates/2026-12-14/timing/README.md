# The Stage · Can calibration masquerade as a one-second delay?

**An unchanged clock can appear almost a second early.** In a simulation where the second transition had a different conversion despite full-scale calibration, the rise/fall method returned an estimate in every one of 600 zero-delay events. Its mean signed error was −0.979 seconds. Independent interior references corrected that problem in a follow-up simulation, but only when the calibration represented the transition.

These are original numerical experiments. The programs generate every signal, nuisance value and reference locally. The results provide no physical sensor measurements, oxygen delivery rates, clinical evidence or live control validation.

## Read the experiments in order

1. [Matching levels across transitions](levels.md) tests two rises or two falls. With different ramp shapes and independent gain references, 1,800 of 1,800 estimates came within ±0.25 seconds. That fell to 754 without references. See the [first design](levels-plan.md), [program](levels.py) and [84 score rows](levels.csv).
2. [Pairing a rise with a fall](levels.md#paired-follow-up-on-fresh-simulations) tests whether reversing direction helps. With equal 70-second widths and stable conversion, two rises gave 330 hits and a rise plus a fall gave 1,800. Higher noise with widths of 55 and 70 seconds gave 1,792 hits for the rise/fall pair. A changed conversion gave zero hits. See the [follow-up design](opposite-plan.md), [program](opposite.py) and [36 score rows](opposite.csv).
3. [Moving the calibration readings](interior.md) compares full scale, midpoint and four interior levels. Four levels gave 1,800 hits with current references on the changed conversion and zero on the same traces with a stale calibration. For randomized conversions, higher noise reduced the four-level score to 1,567. See the [design](interior-plan.md), [program](interior.py), [63 paired rows](interior.csv) and [84 single-direction rows](interior_directions.csv).

**Check each direction before averaging.** With the interior settings high by 0.005 on a unit scale in both directions, the paired method scored 1,796 of 1,800 even though only 27 rises and four falls passed separately. Their errors canceled. Opposite setting errors produced a roughly half-second false delay instead. Each method used 16 reference readings per transition, or 32 per pair. Setting different reference levels and changing the estimator may have different practical costs.

## How to read the scores

Each experiment uses fresh pseudorandom seeds, with matched draws across comparisons within that experiment. Repeated presentations do not count as independent events. Each condition has 1,800 events across true offsets of −1, 0 and +1 seconds. A positive offset means channel B lags A. A hit requires an absolute timing error of at most 0.25 seconds. The working target is 95% in each offset group, split by direction in the first experiment. Missing estimates count as misses. Errors in seconds summarize only returned estimates. Blank errors indicate that no estimate was returned.

The plans record the design sequence. These exploratory studies use known transition directions, centered smoothing with future samples and tightly specified noise. A static calibration may fail to describe a changing response. Testing that assumption requires independently measured timing and levels on both rising and falling transitions.

## Reproduce offline

Python and NumPy are the only requirements. Tested with Python 3.13.15 and NumPy 2.5.4. Run the [checker](check_timing.py) from this folder.

~~~sh
python -B check_timing.py
python -B check_timing.py --full
~~~

The first command tests known delays, degenerate inputs, data pairing, file links and selected published counts. The second also runs all three programs in a temporary subdirectory and compares every field in all 267 rows. Counts must match exactly. Rounded timing errors may differ by at most 0.00000011 seconds. The full check needs write access to the folder. Neither command modifies the saved tables. Running an experiment script directly regenerates its corresponding tables in place.
