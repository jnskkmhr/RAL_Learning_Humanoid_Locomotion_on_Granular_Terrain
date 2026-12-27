"""Pooled firm / sand pile stride statistics over both recordings (Table tab:r-hw-gait). Usage: python pooled.py W"""
import json, sys, numpy as np
S = sys.argv[1]; F = []; P = []; AT = {'firm': [[], []], 'pile': [[], []]}; lead = dur = None
for b in ['15-05-47', '15-08-50']:
    o = np.load(f'{S}/o_{b}.npy', allow_pickle=True).item(); R = json.load(open(f'{S}/strides_{b}.json')); t = o['t']; k = o['k']
    walk = o['cmd'][:, 0] > 0.45; tm = t[walk][np.argmin(k[walk])]
    if lead is None:
        off = json.load(open(f'{S}/align_{b}.json'))['off']; a, e = 1.484 + off, 5.508 + off; lead, dur = tm - a, e - a
    else: a, e = tm - lead, tm - lead + dur
    P += [r for r in R if a <= r['tm'] <= e]; F += [r for r in R if not (a <= r['tm'] <= e)]
    m = (t >= a) & (t <= e)
    for lab, mm in (('firm', walk & ~m), ('pile', m)):
        for f, side in enumerate(('left', 'right')):
            ap = o['names'].index(f'{side}_ankle_pitch_joint'); st = (o['con'][:, f] > 0.5) & mm
            AT[lab][0] += list(o['q'][st, ap]); AT[lab][1] += list(o['tau'][st, ap])
print('strides', len(F), len(P))
for key in ['period', 'swing', 'height', 'arange', 'atq', 'apow', 'power', 'kmean']:
    f = np.array([r[key] for r in F]); p = np.array([r[key] for r in P])
    print(f'{key:7s} {f.mean():.3f} ± {f.std(ddof=1):.3f} | {p.mean():.3f} ± {p.std(ddof=1):.3f} | {100 * (p.mean() / f.mean() - 1):+.1f}%  d/sd {(p.mean()-f.mean())/f.std(ddof=1):.2f}')
for lab in AT: print(lab, 'stance ankle torque-angle r', np.corrcoef(AT[lab][0], AT[lab][1])[0, 1])
