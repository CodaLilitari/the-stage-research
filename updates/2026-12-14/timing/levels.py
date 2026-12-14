"""Clock-shift recovery using shared levels. Synthetic data only. No network."""
import csv
from pathlib import Path
import numpy as np

SCENARIOS = ['logistic', 'mixed', 'gain', 'reference', 'noise', 'near', 'change']
LEVELS = np.linspace(.30, .70, 21)
LAGS = np.linspace(-2., 2., 401)
N = 300


def logit_fit(t,x):
    keep=(x>=.2)&(x<=.8)
    count=keep.sum(axis=1)
    assert np.all(count>=15)
    u=np.where(keep,x,.5)
    z=np.log(u/(1-u))
    tmean=(t*keep).sum(axis=1)/count
    tcenter=(t-tmean[:,None])*keep
    slope=(z*tcenter).sum(axis=1)/(tcenter*tcenter).sum(axis=1)
    assert np.all(slope>0)
    return tmean-(z.sum(axis=1)/count)/slope,1/slope


def smooth(x):
    return (x[:-2]+x[1:-1]+x[2:])/3


def profile(ramp,fall):
    """Mean A value at the times of the central B crossings, shifted by trial lag."""
    ta,a,tb,b = ramp
    ta, a, tb, b = ta[1:-1], smooth(a), tb[1:-1], smooth(b)
    b = 1-b if fall else b
    levels=1-LEVELS if fall else LEVELS
    j = np.searchsorted(np.maximum.accumulate(b), levels)
    if j.min()==0 or j.max()==len(b):
        return np.full(len(LAGS),np.nan)
    t = tb[j-1]+(levels-b[j-1])*(tb[j]-tb[j-1])/(b[j]-b[j-1])
    values=np.interp(t[None,:]-LAGS[:,None],ta,a,left=np.nan,right=np.nan)
    return values.mean(axis=1)


def recover(r1,r2,fall,second_fall=None):
    diff=profile(r1,fall)-profile(r2,fall if second_fall is None else second_fall)
    if not np.all(np.isfinite(diff)):
        return np.nan
    # Include a single exact grid zero and reject flat runs of exact zeros.
    exact=np.flatnonzero(diff==0)
    edges=np.flatnonzero(diff[:-1]*diff[1:]<0)
    if len(exact)+len(edges)!=1:
        return np.nan
    if len(exact):
        return LAGS[exact[0]]
    j=edges[0]
    return LAGS[j]+(LAGS[j+1]-LAGS[j])*diff[j]/(diff[j]-diff[j+1])


def create(condition,d,fall,n=N,*,widths=None,seed=None):
    # Paired draws by condition, independently seeded offset and direction strata.
    rng=np.random.default_rng(6821460+int(d)+3*int(fall) if seed is None else seed)
    ramps=[]
    sigma=.005 if condition=='noise' else .002
    displacement=rng.uniform(-.32,.32,(n,1))
    for h,width in enumerate(widths or [55 if condition=='near' else 25,70]):
        center=rng.uniform(-8,8,(n,1))
        sampled_gain=rng.uniform(.98,1.02,(n,1))
        gain=1. if condition in ('mixed','logistic') else sampled_gain
        ref=gain+sigma*rng.normal(size=(n,16)).mean(axis=1,keepdims=True)
        times=np.arange(-115.,116.)
        ta=times+rng.random((n,1))
        tb=times+rng.random((n,1))
        def shape(t):
            z=(t-center)/width
            if h==0 or condition=='logistic':
                p=1/(1+np.exp(-np.log(16.)*z))
            else:
                scale=np.log(np.log(.2)/np.log(.8))
                p=np.exp(-np.log(2.)*np.exp(-scale*z))
            return 1-p if fall else p
        a=shape(ta)
        u=shape(tb-d)
        if condition=='logistic':
            b=u/(u+(1-u)*np.exp(displacement))
        else:
            b=u**(1.45 if condition=='change' and h==1 else 1.35)
        a+=sigma*rng.normal(size=a.shape)
        b=b*gain+sigma*rng.normal(size=b.shape)
        if condition in ('reference','noise','near','change'):
            b=b/ref
        ramps.append((ta,a,tb,b))
    return ramps


def estimate(ramps,fall):
    parts=[]
    for ta,a,tb,b in ramps:
        # Inverting both signals on a fall reverses the logit signs.
        t,tau=logit_fit(ta,1-a if fall else a)
        other,_=logit_fit(tb,1-b if fall else b)
        parts.append((other-t,tau))
    (da,ta),(db,tb)=parts
    ordinary=(da*tb-db*ta)/(tb-ta)
    paired=np.array([recover(x,y,fall) for x,y in zip(zip(*ramps[0]),zip(*ramps[1]))])
    return ordinary,paired


def run():
    for k in SCENARIOS:
        for fall in (False,True):
            for d in (-1,0,1):
                results=estimate(create(k,d,fall),fall)
                for method,values in zip(('ordinary','levels'),results):
                    e=np.abs(values-d)
                    finite=np.isfinite(e)
                    yield dict(scenario=k,direction='fall' if fall else 'rise',offset=d,
                               method=method,n=len(e),answered=int(finite.sum()),
                               hits=int((e<=.25).sum()),
                               mae=round(float(e[finite].mean()),7) if finite.any() else '')


def tests():
    t=np.arange(-80.,81.)
    for down in (False,True):
        for d in (-1.,0.,1.):
            def line(q):
                slope=(-1. if down else 1.)/q
                return t,.5+t*slope,t,.5+(t-d)*slope
            a,b=line(80),line(140)
            assert abs(recover(a,b,down)-d)<1.e-10
            assert abs(recover(b,a,down)-d)<1.e-10
            assert np.isnan(recover(a,a,down))
            assert np.isnan(recover(a,(*b[:3],np.zeros_like(t)),down))
    for dd in (-1,0,1):
        a,b=create('gain',dd,False,6),create('reference',dd,False,6)
        for x,y in zip(a,b):
            for u,v in zip(x[:3],y[:3]):
                assert np.array_equal(u,v)
            assert np.allclose(np.ptp(x[3]/y[3],axis=1),0)


if __name__=='__main__':
    assert __debug__
    tests()
    rows=list(run())
    with Path(__file__).with_suffix('.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    for k in SCENARIOS:
        for method in ('ordinary','levels'):
            cells=[r for r in rows if r['scenario']==k and r['method']==method]
            print(k,method,[r['hits'] for r in cells],sum(r['hits'] for r in cells),
                  'rejected',sum(r['n']-r['answered'] for r in cells))
