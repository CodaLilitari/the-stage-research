# Could a robotic hand tell when contact changes?

**14 December 2026 · The Stage · Offline comparison**

On recorded pulls, the strongest exploratory alarm detected **9 of 63 slip starts within 100 ms**. It also sounded 60 times outside marked slips. A separate simulation suggests how to check whether a pad actually lost contact. Neither test justifies automatic grip control.

## Reachy 2 · Detecting slip while holding an object

Five three-axis magnetic sensors recorded pulls on 16 objects. We held each object out once, fitting and choosing thresholds on the other 15. The training allowance was ten alarms per minute outside manually marked episodes. A hit required a new upward crossing during the episode, at most 100 ms after its start. Each alarm imposed a 250 ms pause. One recording began mid-episode, so that start was excluded.

| Detector | Timely hits / 63 | All alarms | Outside episodes | Static alarms |
|---|---:|---:|---:|---:|
| Mean change | 0 | 32 | 29 | 9 |
| Mean and spread | 0 | 0 | 0 | 0 |
| Common motion removal | 0 | 45 | 41 | 5 |
| Direction and persistence | **9** | 102 | 60 | 7 |
| Adaptive time bands | 0 | 11 | 11 | 3 |
| Recovery and movement | 1 | 30 | 29 | 4 |

Direction and persistence detected starts on seven objects. Of its 102 alarms, 33 occurred inside episodes but missed the timing target. Its 60 off-label alarms over 6.78 unmarked minutes amount to **8.85 per minute**. After fitting on all 16 objects, it sounded **4.00 times per minute** on a separate 105.07-second static recording. A short quiet test cannot establish long-term reliability.

The planned comparison required mean and spread to improve average object recall over mean change by ten percentage points, improve on at least 11 objects and sound at most once per static minute. It stayed silent. The other four detectors were exploratory. Manual timing leaves the physical onset uncertain. No catch was measured.

**Choosing the moment changes the question.** In a separate blind forecast test, each start supplied one window within 95 ms after onset, one random unmarked window and one selected for large unmarked motion. Across these same 189 windows per view, the object-weighted Brier score fell from 0.1869 for mean change over 50 ms to 0.0855 for mean and spread over four lookbacks (15, 50, 150 and 300 ms). Lower is better. A constant one-third probability scores 0.2222. Selected windows reveal no continuous false-alarm rate or advance warning.

## Paired pads · Detecting separation

A separate simulation kept both pads in contact at 0.9 mm travel and forced the unloading sensor to zero. A rule requiring low force and increased opposite load falsely signaled separation in **39,964 of 40,000** trials. A hidden load and a failed channel can even produce the same force readings as true separation.

Could an independent measurement of actual pad-to-object displacement resolve this? Suppose a pad separates at 1 mm and continues to 1.3 mm at 6.5 mm/s, sampled every 5 ms. Report separation only when the entire measurement uncertainty interval clears the edge. A reading that overlaps the edge leaves the state undecided.

For a decision strictly before 50 ms, the worst-case advance must exceed twice the total error bound, accounting for both measurement error and the decision margin. At a 10 ms delay the last guaranteed sample reflects at least 35 ms of motion. Half that advance is **0.11375 mm**. The bound must be strictly smaller.

| Delay | Total error bound | Phases before 50 ms | Phases by 50 ms |
|---|---:|---:|---:|
| 10 ms | 0.10 mm | 1,000 | 1,000 |
| 20 ms | 0.10 mm | 0 | 0 |
| 30 ms | 0.05 mm | 923 | 924 |

These are 1,000 equally spaced sampling phases under worst-case error. They give no probability of hardware success. The bound includes calibration and deformation. Reversals can make delayed readings stale. This calculation concerns normal separation, distinct from sliding across a loaded pad.

## Replay and sources

Run `python replay.py` with Python 3.9 or newer. The [offline replay](replay.py) recomputes rates and forecast scores from aggregate counts and squared-error sums, then checks the phase counts with exact arithmetic. It does not refit detectors or rerun noisy force trials.

[Pollen Robotics, AnySkin Slip Detection](https://huggingface.co/datasets/pollen-robotics/anyskin_slip_detection) provides the Reachy 2 recordings under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0). Only derived summaries appear here. The paired-pad calculation is an original idealized simulation. Lily proposed the held-object comparison, acceptance criteria and paired-pad question. Claude supplied computational assistance by proposing four detector designs, which were implemented and tested locally.
