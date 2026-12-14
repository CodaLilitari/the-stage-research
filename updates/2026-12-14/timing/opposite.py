"""Local extension of levels.py. Pair one rise with either a rise or a fall."""
import csv
from pathlib import Path
import numpy as np
from levels import create, recover

N=600
TESTS=[('reference',25),('reference',55),('reference',70),
       ('noise',55),('gain',55),('change',55)]


def compare(condition,width,d):
    kw=dict(widths=(width,70),seed=9510895+d,n=N)
    first,up=create(condition,d,False,**kw)
    down=create(condition,d,True,**kw)[1]
    assert np.array_equal(up[0],down[0]) and np.array_equal(up[2],down[2])
    for fall,second in [(False,up),(True,down)]:
        cases=list(zip(zip(*first),zip(*second)))
        x=np.array([recover(a,b,False,fall) for a,b in cases])
        swapped=[recover(b,a,fall,False) for a,b in cases[:3]]
        assert np.allclose(x[:3],swapped,equal_nan=True)
        errors=abs(x-d)
        valid=np.isfinite(x)
        yield dict(condition=condition,width=width,offset=d,
                   pairing='rise_fall' if fall else 'rise_rise',n=N,
                   returned=int(valid.sum()),hits=int((errors<=.25).sum()),
                   mae=round(float(errors[valid].mean()),7) if valid.any() else '',
                   worst=round(float(errors[valid].max()),7) if valid.any() else '')


def test():
    # A nonlinear conversion with crossing times known at symmetric levels.
    t=np.arange(-90,91.)
    for d in (-1.5,0,.8):
        def ramp(c,s):
            def a(t):
                return .5+s*(t-c)/140
            return t,a(t),t,a(t-d)**2
        a,b=ramp(0,1),ramp(5,-1)
        assert abs(recover(a,b,False,True)-d)<.005
        assert abs(recover(b,a,True,False)-d)<.005
        assert np.isnan(recover(a,a,False,False))


if __name__=='__main__':
    assert __debug__
    test()
    rows=[]
    for k,w in TESTS:
        group=[row for d in (-1,0,1) for row in compare(k,w,d)]
        rows.extend(group)
        for cells in (group[::2],group[1::2]):
            print(k,w,cells[0]['pairing'],[r['hits'] for r in cells],
                  sum(r['hits'] for r in cells),'rejected',sum(N-r['returned'] for r in cells))
    with Path(__file__).with_suffix('.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
