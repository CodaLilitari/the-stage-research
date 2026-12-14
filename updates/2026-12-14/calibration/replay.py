"""Check the archived and perturbed forecast summaries without provider calls."""
import csv
from statistics import mean
from pathlib import Path


def main():
    with Path(__file__).with_name('comparison.csv').open(encoding='utf-8',newline='') as f:
        records=list(csv.DictReader(f))
    assert len(records)==20
    keys=['raw','masked','timed','least_squares','reordered']
    ids=set()
    for kind,truth,n in [('observed',[1.013,1.113,1.112,1.330,1.083],5),
                         ('drift',[2.472,3.922,1.431,1.331,4.090],10)]:
        group=[r for r in records if r['scenario']==kind]
        assert len(group)==10 and len({r['cruise'] for r in group})==10
        ids.update(r['cruise'] for r in group)
        assert all(float(r[k])>=0 for k in keys for r in group)
        means=[round(mean(float(r[k]) for r in group),3) for k in keys]
        assert means==truth and sum(float(r['masked'])>float(r['timed']) for r in group)==n
        assert sum(float(r['timed'])<float(r['reordered']) for r in group)==(10 if kind=='drift' else 3)
        print(kind,dict(zip(keys,means)),n,'legs improved')
    assert len(ids)==10


if __name__=='__main__':
    assert __debug__
    main()
