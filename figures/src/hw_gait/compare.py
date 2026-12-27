import json, sys, numpy as np
S = sys.argv[1]
KEYS = ['period', 'swing', 'height', 'arange', 'atq', 'power', 'apow', 'kmean']
out = {}
tmin = {}
for b, name in [('15-05-47', 'run1'), ('15-08-50', 'run2')]:
    o = np.load(f'{S}/o_{b}.npy', allow_pickle=True).item(); R = json.load(open(f'{S}/strides_{b}.json')); t = o['t']; k = o['k']
    walk = o['cmd'][:, 0] > 0.45; tw0, tw1 = t[walk][[0, -1]]
    tm = t[walk][np.argmin(k[walk])]; tmin[name] = tm
    if name == 'run1':
        off = json.load(open(f'{S}/align_{b}.json'))['off']; a, e = 1.484 + off, 5.508 + off; lead = tm - a; dur = e - a
        print('run1 annotated', a, e, 'estimate minimum at', tm, 'lead', lead, 'dur', dur)
    else:
        a, e = tm - lead, tm - lead + dur; print('run2 window', a, e, 'estimate minimum at', tm)
    for var, (aa, ee) in {'base': (a, e), '-0.3': (a - .3, e - .3), '+0.3': (a + .3, e + .3)}.items():
        pile = [r for r in R if aa <= r['tm'] <= ee]; firm = [r for r in R if not (aa <= r['tm'] <= ee)]
        s = f'{name} {var:5s} n {len(firm)}/{len(pile)} '
        for key in KEYS:
            f = np.array([r[key] for r in firm]); p = np.array([r[key] for r in pile])
            s += f'| {key} {f.mean():.3f}±{f.std(ddof=1):.3f} / {p.mean():.3f}±{p.std(ddof=1):.3f} ({100 * (p.mean() / f.mean() - 1):+.0f}%) '
        print(s)
    m = (t >= a) & (t <= e); mf = walk & ~m
    print(name, 'cmd vx firm/pile', o['cmd'][mf, 0].mean(), o['cmd'][m, 0].mean(), 'cmd wz abs max', np.abs(o['cmd'][walk, 5]).max(), 'est vx firm/pile', o['vx'][mf].mean(), o['vx'][m].mean())
    print(name, 'k: firm mean', k[mf].mean(), 'firm min', k[mf].min(), 'pile mean', k[m].mean(), 'pile min', k[m].min(), '| after pile until stop mean', k[(t > e) & walk].mean(), '| standing before', k[t < tw0 - 1].mean(), 'standing after', k[t > tw1 + 3].mean())
    # ankle torque-angle in stance, pooled
    names = o['names']
    for lab, mm in (('firm', mf), ('pile', m)):
        A = []; T = []
        for f, side in enumerate(('left', 'right')):
            ap = names.index(f'{side}_ankle_pitch_joint'); st = (o['con'][:, f] > 0.5) & mm
            A += list(np.degrees(o['q'][st, ap])); T += list(o['tau'][st, ap])
        A = np.array(A); T = np.array(T); c = np.corrcoef(A, T)[0, 1]; sl = np.polyfit(A, T, 1)[0]
        print(f'   {name} {lab} stance ankle: angle mean {A.mean():.1f} sd {A.std():.1f} deg, torque mean {T.mean():.1f} sd {T.std():.1f} Nm, slope {sl:.2f} Nm/deg, r {c:.2f}, n {len(A)}')
