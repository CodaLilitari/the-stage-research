"""Predict published human split-liver assays 24 hours ahead, withholding whole donors."""
import argparse
import hashlib
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


SOURCE = 'd0f921ad027a815225e873444f0b45685093a30564d0f2eb4dce80d956c2437a'
FIELDS = {
    'atp': (13, 3, 'ATP'), 'fv': (3, 98, 'FACTOR V'),
    'oxygen': (5, 2, 'O2 consumption'), 'ha': (10, 2, 'HA flow'), 'pv': (10, 76, 'PV flow'),
}
UNITS = {'atp': 'tissue biopsy ATP, micromoles per gram protein',
         'fv': 'perfusate Factor V activity, percent'}
DESIGNS = {
    'flows': ['target_hour', 'ha', 'pv'],
    'flows_oxygen': ['target_hour', 'ha', 'pv', 'oxygen'],
    'flows_oxygen_history': ['target_hour', 'ha', 'pv', 'oxygen', 'prior', 'prior_age'],
}


def extract(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Source Data workbook SHA-256 mismatch")
    observed, censored = [], []
    with ZipFile(path) as archive:
        strings = [''.join(x.itertext()) for x in ET.fromstring(archive.read('xl/sharedStrings.xml'))]
        for field, (sheet, header, label) in FIELDS.items():
            xml = ET.fromstring(archive.read(f'xl/worksheets/sheet{sheet}.xml'))
            rows = {}
            for row in xml.findall('.//{*}row'):
                cells = {}
                for cell in row.findall('{*}c'):
                    value = cell.findtext('{*}v')
                    if value is not None:
                        col = re.match('[A-Z]+', cell.get('r'))[0]
                        cells[col] = strings[int(value)] if cell.get('t') == 's' else value
                rows[int(row.get('r'))] = cells
            assert any(label in rows.get(i,{}).get('A','') for i in range(max(1,header-2),header))
            ids = {k: re.fullmatch(r'X(\d+)([LR])', v.strip()) for k, v in rows[header].items()}
            for i in range(header+1, header+30):
                row = rows.get(i, {})
                time = next((row[c] for c in ['A','B'] if 'post' in row.get(c,'').lower()), '')
                if not time:
                    continue
                t = int(re.search(r'\d+', time)[0])
                for c, specimen in ids.items():
                    if specimen is None or c not in row:
                        continue
                    entry = dict(donor=specimen[1], lobe=specimen[2], metric=field, hour=t)
                    try:
                        value = float(row[c])
                    except ValueError:
                        censored.append({**entry, 'reported': row[c]})
                        continue
                    observed.append({**entry, 'value': value})
    obs = pd.DataFrame(observed)
    assert not obs.duplicated(['donor','lobe','metric','hour']).any()
    return obs, pd.DataFrame(censored)


def trajectories(obs):
    z = obs.pivot_table(index=['donor','lobe','hour'], columns='metric',values='value').reset_index()
    tests = []
    for (donor, lobe), sequence in z.groupby(['donor','lobe']):
        for case in sequence.itertuples():
            cutoff = case.hour - 24
            # All views use exactly the same observed holdouts. No filling from a later time.
            history = sequence[sequence.hour <= cutoff]
            circuit = history.dropna(subset=['ha','pv','oxygen']).tail(1)
            if circuit.empty or cutoff - circuit.iloc[0].hour > 12:
                continue
            for target in UNITS:
                prior = history.dropna(subset=[target]).tail(1)
                actual = getattr(case,target)
                if pd.isna(actual) or prior.empty or cutoff-prior.iloc[0].hour > 48:
                    continue
                h = prior.iloc[0]
                c = circuit.iloc[0]
                tests.append(dict(donor=donor,lobe=lobe,target_hour=case.hour,cutoff=cutoff,
                    target=target,actual=actual,prior=h[target],prior_age=cutoff-h.hour,
                    circuit_hour=c.hour,ha=c.ha,pv=c.pv,oxygen=c.oxygen))
    return pd.DataFrame(tests)


def score(cases):
    """Give each donor equal total weight in fitting. Print both scoring weights."""
    rows = []
    for target, cohort in cases.groupby("target"):
        for donor, held in cohort.groupby("donor"):
            training = cohort.loc[cohort.donor != donor]
            weights = 1 / training.groupby("donor").donor.transform("size")
            weights = weights / weights.mean()
            forecasts = {"last_measurement": held.prior.to_numpy()}
            for design, features in DESIGNS.items():
                model = make_pipeline(StandardScaler(), Ridge(alpha=8))
                model.fit(training[features], training.actual, ridge__sample_weight=weights)
                forecasts[design] = model.predict(held[features])
            for design, predictions in forecasts.items():
                errors = abs(held.actual.to_numpy() - predictions)
                rows.append({"target": target, "design": design, "donor": donor,
                             "observations": len(errors), "sum_error": errors.sum(),
                             "donor_mae": errors.mean()})

    for (target, design), group in pd.DataFrame(rows).groupby(["target", "design"]):
        n = group.observations.sum()
        print(f"{target:3} {design:22} {n:4d} {len(group):6d} "
              f"{group.sum_error.sum()/n:9.3f} {group.donor_mae.mean():9.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path, help="The authors' unmodified Source Data workbook")
    observations, _ = extract(parser.parse_args().workbook)
    eligible = trajectories(observations)
    print("Assay, predictor, observations, donors, observation MAE, equal-donor MAE")
    score(eligible)
