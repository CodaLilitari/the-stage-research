"""Equal reference count, different locations. Local synthetic signals only."""
import csv
from pathlib import Path
import numpy as np
from levels import recover

N=600
FOUR=np.array([.30,.45,.55,.70])
CASES=('same','change','stale','random','noise','positive','directional')


def crossing(t,v,targets,fall):
    """One linearly interpolated first crossing per row and requested level."""
    v=(v[:,:-2]+v[:,1:-1]+v[:,2:])/3
    t=t[:,1:-1]
    if fall:
        v=-v
        targets=-targets
    mask=v[:,:,None]>=targets[:,None,:]
    j=mask.argmax(axis=1)
    i=np.arange(len(v))[:,None]
    valid=(j>0)
    j=np.maximum(1,j)
    with np.errstate(invalid='ignore',divide='ignore'):
        result=t[i,j-1]+(targets-v[i,j-1])*(t[i,j]-t[i,j-1])/(v[i,j]-v[i,j-1])
    return np.where(valid,result,np.nan)


def estimate_direct(ta,a,tb,b,levels,q,fall):
    x=np.broadcast_to(levels,q.shape)
    return (crossing(tb,b,q,fall)-crossing(ta,a,x,fall)).mean(axis=1)


def stimuli(case,d):
    # One seed per offset. Data shared across all placements and scenarios.
    rng=np.random.default_rng(40630200+d)
    sd=.005 if case=='noise' else .002
    for fall,w in ((False,55),(True,70)):
        c=rng.uniform(-8,8,(N,1))
        gain=rng.uniform(.98,1.02,(N,1))
        powers=rng.uniform(1.1,1.7,(N,1))
        if case in ('same','change','stale'):
            powers[:]=1.45 if fall and case!='same' else 1.35
        t=np.arange(-115,116.)
        ta,tb=t+rng.random((N,1)),t+rng.random((N,1))
        def signal(u):
            z=(u-c)/w
            if fall:
                factor=np.log(np.log(.2)/np.log(.8))
                return 1-np.exp(-np.log(2)*np.exp(-factor*z))
            return 1/(1+np.exp(-np.log(16)*z))
        a=signal(ta)+sd*rng.standard_normal(ta.shape)
        b=gain*signal(tb-d)**powers+sd*rng.standard_normal(tb.shape)
        calibration=1.35 if case=='stale' and fall else powers
        err=.005 if case in ('positive','directional') else 0.
        if fall and case=='directional':
            err*=-1
        noise=sd*rng.standard_normal((N,16))
        refs=[]
        for targets in ([1.],[.5],FOUR):
            levels=np.asarray(targets)
            x=levels if levels[0]==1 else levels+err
            values=gain*x**calibration+noise.reshape(N,len(levels),-1).mean(axis=2)
            refs.append(values)
        yield (ta,a,tb,b),refs


def compare(case,d,by_direction=None):
    normalized=[]
    mid,four=[],[]
    for j,(ramp,(full,q1,q4)) in enumerate(stimuli(case,d)):
        ta,a,tb,b=ramp
        normalized.append((ta,a,tb,b/full))
        mid.append(estimate_direct(*ramp,[.5],q1,bool(j)))
        four.append(estimate_direct(*ramp,FOUR,q4,bool(j)))
        if by_direction is not None:
            for method,values in [('midpoint',mid[-1]),('four',four[-1])]:
                err=values-d
                assert np.isfinite(err).all()
                by_direction.append(dict(case=case,offset=d,direction='fall' if j else 'rise',
                                         method=method,n=N,hits=int((abs(err)<=.25).sum()),
                                         mae=round(float(abs(err).mean()),7),
                                         bias=round(float(err.mean()),7)))
    up,down=normalized
    pairs=zip(zip(*up),zip(*down))
    previous=np.asarray([recover(x,y,False,True) for x,y in pairs])
    return {'endpoint':previous,'midpoint':np.mean(mid,axis=0),'four':np.mean(four,axis=0)}


def checks():
    t=np.arange(-100,101.)[None,:]
    for fall in [False,True]:
        k=(-1 if fall else 1)/200
        for d in (-.375,0.,1.25):
            a=.5+k*t
            b=1.23*(.5+k*(t-d))+.012
            q=1.23*FOUR[None,:]+.012
            assert abs(estimate_direct(t,a,t,b,FOUR,q,fall)[0]-d)<1e-11
            assert np.isnan(estimate_direct(t,a,t,b,FOUR,0*q+3,fall)[0])
    for (r1,f1),(r2,f2) in zip(stimuli('change',0),stimuli('stale',0)):
        assert all(np.array_equal(u,v) for u,v in zip(r1,r2))
        assert np.array_equal(f1[0],f2[0])
    # Exact impersonation of a one-second shift, unchanged endpoints.
    k=np.log(16.)/70
    for sign in (-1,1):
        p=1/(1+np.exp(-sign*k*t))
        q=p/(p+(1-p)*np.exp(sign*k))
        assert np.max(abs(q-1/(1+np.exp(-sign*k*(t-1)))))<1e-14


if __name__=='__main__':
    assert __debug__
    checks()
    rows,by_direction=[],[]
    for case in CASES:
        for d in (-1,0,1):
            for method,est in compare(case,d,by_direction).items():
                e=est-d
                good=e[np.isfinite(e)]
                rows.append(dict(case=case,offset=d,method=method,n=N,returned=len(good),
                                 hits=int((abs(good)<=.25).sum()),
                                 mae=round(float(abs(good).mean()),7) if len(good) else '',
                                 bias=round(float(good.mean()),7) if len(good) else ''))
        for group in (rows[-9::3],rows[-8::3],rows[-7::3]):
            print(case,group[0]['method'],[r['hits'] for r in group],
                  sum(r['hits'] for r in group),sum(N-r['returned'] for r in group))
    with Path(__file__).with_suffix('.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    with Path(__file__).with_name('interior_directions.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(by_direction[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(by_direction)
