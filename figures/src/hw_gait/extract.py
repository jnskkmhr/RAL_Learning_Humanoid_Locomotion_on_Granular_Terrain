import sys, numpy as np
from mcap.reader import make_reader
from mcap_ros2.decoder import DecoderFactory
from collections import defaultdict
f, out = sys.argv[1], sys.argv[2]
r = make_reader(open(f, 'rb')); fac = DecoderFactory()
T = defaultdict(list); D = defaultdict(list); meta = {}
for s, c, m in r.iter_messages():
    k = c.topic
    if k in ('/tf_static', '/robot_description'):
        d = fac.decoder_for(c.message_encoding, s)(m.data)
        if k == '/robot_description': open(out + '.urdf', 'w').write(d.data)
        else: meta['tf_static'] = [(t.header.frame_id, t.child_frame_id) for t in d.transforms]
        continue
    d = fac.decoder_for(c.message_encoding, s)(m.data)
    T[k].append(m.log_time * 1e-9)
    if k == '/tf':
        for t in d.transforms:
            D['/tf:' + t.header.frame_id + '>' + t.child_frame_id].append([m.log_time * 1e-9, t.transform.translation.x, t.transform.translation.y, t.transform.translation.z, t.transform.rotation.x, t.transform.rotation.y, t.transform.rotation.z, t.transform.rotation.w])
    elif s.name.endswith('JointState'):
        meta[k + ':names'] = list(d.name)
        D[k + ':pos'].append(list(d.position)); D[k + ':vel'].append(list(d.velocity)); D[k + ':eff'].append(list(d.effort))
    elif s.name.endswith('TwistStamped'):
        D[k].append([d.twist.linear.x, d.twist.linear.y, d.twist.linear.z, d.twist.angular.x, d.twist.angular.y, d.twist.angular.z])
    elif s.name.endswith('PoseStamped'):
        p = d.pose; D[k].append([p.position.x, p.position.y, p.position.z, p.orientation.x, p.orientation.y, p.orientation.z, p.orientation.w])
    elif s.name.endswith('Odometry'):
        p = d.pose.pose; t = d.twist.twist
        D[k].append([p.position.x, p.position.y, p.position.z, p.orientation.x, p.orientation.y, p.orientation.z, p.orientation.w, t.linear.x, t.linear.y, t.linear.z])
    else:
        D[k].append(list(d.data))
        if k + ':layout' not in meta: meta[k + ':layout'] = str(d)[:300]
for k, v in meta.items(): print(k, v)
o = {}
for k, v in D.items():
    try: o[k] = np.array(v, float)
    except Exception as e: print('ragged', k, {len(x) for x in v})
for k, v in T.items(): o['t:' + k] = np.array(v)
for k, v in o.items(): print(k, v.shape)
np.savez(out + '.npz', **{k.replace('/', '|'): v for k, v in o.items()})
np.save(out + '_names.npy', np.array(meta['/joint_states:names']))
