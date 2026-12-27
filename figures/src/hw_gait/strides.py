"""Stride statistics of the hardware terrain-transition recordings (0.5 m/s, firm ground, sand pile, firm ground)."""
import json, sys, numpy as np, xml.etree.ElementTree as ET
np.set_printoptions(precision=3, suppress=True, linewidth=220)
S = sys.argv[1]
LEG = ['hip_pitch', 'hip_roll', 'hip_yaw', 'knee', 'ankle_pitch', 'ankle_roll']
def qmat(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def rpy(r, p, y):
    cr, sr, cp, sp, cy, sy = np.cos(r), np.sin(r), np.cos(p), np.sin(p), np.cos(y), np.sin(y)
    return np.array([[cy*cp, cy*sp*sr-sy*cr, cy*sp*cr+sy*sr], [sy*cp, sy*sp*sr+cy*cr, sy*sp*cr-cy*sr], [-sp, cp*sr, cp*cr]])
def rod(a, th):
    a = a / np.linalg.norm(a); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K
def chain(urdf, side):
    J = {j.get('name'): j for j in ET.parse(urdf).getroot().findall('joint')}
    out = []
    for n in LEG:
        j = J[f'{side}_{n}_joint']; o = j.find('origin')
        out.append((np.array(o.get('xyz', '0 0 0').split(), float), rpy(*np.array(o.get('rpy', '0 0 0').split(), float)), np.array(j.find('axis').get('xyz').split(), float)))
    return out
def foot_pos(ch, q):  # ankle roll link origin in the pelvis frame
    p = np.zeros(3); R = np.eye(3)
    for (xyz, R0, ax), th in zip(ch, q):
        p = p + R @ xyz; R = R @ R0 @ rod(ax, th)
    return p
def load(b):
    d = {k.replace('|', '/'): v for k, v in np.load(f'{S}/run_{b}.npz').items()}
    names = list(np.load(f'{S}/run_{b}_names.npy'))
    t = d['t:/joint_states']; t0 = t[0]
    def at(key, tk):  # nearest earlier sample of another topic
        i = np.clip(np.searchsorted(d['t:' + tk], t, side='right') - 1, 0, len(d[key]) - 1); return d[key][i]
    o = dict(t=t - t0, names=names, q=d['/joint_states:pos'], dq=d['/joint_states:vel'], tau=d['/joint_states:eff'],
             cmd=at('/command_twist', '/command_twist'), k=at('/distillation/decoder_output', '/distillation/decoder_output')[:, 0],
             con=at('/estimator/contact', '/estimator/contact'), quat=at('/base_pose', '/base_pose')[:, 3:7], vx=at('/estimator/twist', '/estimator/twist')[:, 0])
    z = []
    for side in ('left', 'right'):
        ch = chain(f'{S}/run_{b}.urdf', side); idx = [names.index(f'{side}_{n}_joint') for n in LEG]
        z.append([(qmat(o['quat'][i]) @ foot_pos(ch, o['q'][i, idx]))[2] for i in range(len(t))])
    o['fz'] = np.array(z).T  # foot height relative to the pelvis, gravity aligned
    return o
def strides(o):
    t = o['t']; names = o['names']; walk = o['cmd'][:, 0] > 0.45
    legidx = [names.index(f'{s}_{n}_joint') for s in ('left', 'right') for n in LEG]
    P = np.abs(o['tau'][:, legidx] * o['dq'][:, legidx]).sum(1)
    o['P'] = P
    rows = []
    for f, side in enumerate(('left', 'right')):
        c = o['con'][:, f] > 0.5
        lo = np.where(c[:-1] & ~c[1:])[0] + 1  # lift-off samples
        ap = names.index(f'{side}_ankle_pitch_joint')
        for a, b in zip(lo[:-1], lo[1:]):
            if not walk[a:b].all(): continue
            sl = slice(a, b); sw = ~c[sl]; st = c[sl]
            if st.sum() < 3 or sw.sum() < 3: continue
            rel = o['fz'][sl, f] - o['fz'][sl, 1 - f]
            tq = o['tau'][sl, ap]; an = o['q'][sl, ap]
            rows.append(dict(foot=f, t0=t[a], t1=t[b], tm=0.5 * (t[a] + t[b]), period=t[b] - t[a], swing=sw.sum() * np.median(np.diff(t)),
                             height=rel[sw].max() * 100, arange=np.degrees(an.max() - an.min()), atq=np.abs(tq[st]).max(), power=P[sl].mean(),
                             kmean=o['k'][sl].mean(), kmin=o['k'][sl].min(),
                             aslope=np.polyfit(an[st], tq[st], 1)[0], avel=np.degrees(np.abs(o['dq'][sl, ap][st]).mean()),
                             apow=np.abs(tq * o['dq'][sl, ap]).mean(), vx=o['vx'][sl].mean()))
    return rows
if __name__ == '__main__':
    fig = json.load(open(sys.argv[2]))['hardware']; fs = fig['stiffness_TSL']
    for b in ['15-05-47', '15-08-50']:
        o = load(b); R = strides(o); t = o['t']
        print('=====', b, 'walk', t[o['cmd'][:, 0] > 0.45][[0, -1]], 'cmd mean', o['cmd'][o['cmd'][:, 0] > 0.45, 0].mean(), 'strides', len(R))
        # align the stiffness trace of the paper figure with this bag
        ft = np.array(fs['t']); fy = np.array(fs['y']); best = None
        for off in np.arange(0, t[-1] - 7, 0.02):
            e = np.sqrt(np.mean((np.interp(ft + off, t, o['k']) - fy) ** 2))
            if best is None or e < best[0]: best = (e, off)
        print('figure alignment rms, offset', best, 'shaded in bag time', np.array(fig['soft_patch_s']) + best[1])
        np.save(f'{S}/o_{b}.npy', o, allow_pickle=True); json.dump(R, open(f'{S}/strides_{b}.json', 'w')); json.dump(dict(off=best[1], rms=best[0]), open(f'{S}/align_{b}.json', 'w'))
        tm = np.array([r['tm'] for r in R]); 
        for a in np.arange(t[o['cmd'][:, 0] > 0.45][0], t[o['cmd'][:, 0] > 0.45][-1], 1.0):
            m = (tm >= a) & (tm < a + 1)
            if m.sum(): print(f'{a:5.1f} n={m.sum()}', ' '.join(f"{k}={np.mean([r[k] for r, mm in zip(R, m) if mm]):.2f}" for k in ['kmin', 'period', 'swing', 'height', 'arange', 'atq', 'power', 'aslope', 'vx']))
