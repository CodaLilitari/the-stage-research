# Reproducing the 14 December checkpoint

Start in `updates/2026-12-14` in a fresh copy. The commands below use local data only. Python 3.10 or newer with NumPy is sufficient for the timing experiments. The other Python checks use the standard library. The interactive [field note](field-note.html) runs offline in a modern browser after downloading the folder. [The published version](https://richard-pemberton-research.darkahn.chatgpt.site/projects/the-stage/field-note/) links to the corresponding research files online.

~~~sh
python -B oxygen/windows.py
python -B timing/check_timing.py --full
python -B hydraulic/replay.py
python -B touch/replay.py
python -B calibration/replay.py
~~~

* [Oxygen](oxygen/README.md) checks the published window summaries and both controls. The source workbook is available separately under its authors’ terms. An optional source check verifies its hash and original readings.
* [Timing](timing/README.md) recreates artificial signals from the recorded seeds and compares all 267 rows. The simulator supplies the true time offsets only for scoring. The full check needs temporary write space. The tests are exploratory and share draws across conditions.
* [Hydraulics](hydraulic/README.md) verifies the matched correctness indicators. System A used Claude Fable 5.2 and System B used GPT-6.3 Astra. Neither model had access to the test labels in its prompt. Both saw the same examples. The public dataset could have appeared in pretraining. The replay does not regenerate provider forecasts.
* [Touch](touch/README.md) recomputes rates and timing bounds from released aggregates. It does not rerun the detector search, operating hardware or provider calls.
* [Calibration](calibration/README.md) checks the leg-balanced averages in a separate seawater comparison. Those readings are a test of correction methods, in a different medium.

## Failures and omissions

One exploratory model test supplied 360 sets of four raw simulated traces, each with 121 samples. Only 15 requests produced usable forecasts. The other 345 reached a 6,000-token output budget including reasoning. We draw no comparison of forecast accuracy across those raw conditions. The local timing code does not depend on those responses.

The archive includes selected derived summaries, original simulation code, methods, scope and sources. It omits private correspondence, account records, model transcripts and original third-party archives. A computational contributor or provider listing does not imply endorsement. The conclusions do not establish a clinical effect.

## Attribution and reuse

The [project credits](../../ATTRIBUTION.md) and source notices in each study apply. Consistent with the [preceding checkpoint](../2026-12-02/REPRODUCING.md), project-authored code in this update is offered under the [Apache License 2.0](../2026-11-20/Apache-2.0.txt). Original prose, graphics and arrangement of derived results are offered under [CC BY 4.0](../../licenses/CC-BY-4.0.txt) to the extent the project can grant those rights. Original datasets, publications and any other third-party material retain their own terms.

[File hashes](SHA256SUMS) cover the files in this update other than the checksum list itself. Use a checkout with LF line endings for byte-level comparisons.
