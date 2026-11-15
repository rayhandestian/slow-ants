import re, sys
rows = []
for line in open('census.out'):
    d = dict(kv.split('=', 1) for kv in line.split()[1:])
    rows.append(d)
hw = [d for d in rows if d['highway'] == '1']
print("rules:", len(rows), "highway within run:", len(hw))
print("%-9s %7s %-9s %9s %8s %6s %s" % ("rule", "period", "drift", "onset", "periods", "fresh", "freshmin/max exact"))
n_le = 0
for d in hw:
    onset = int(d['onset'])
    flag = '' if onset <= 10_000_000 else '  <-- onset > 10M'
    if onset <= 10_000_000: n_le += 1
    print("%-9s %7s %-9s %9d %8s %6s %s/%s %s%s" % (d['rule'], d['period'], d['absdrift'], onset, d['periods'], d['fresh_per_period'], d['fresh_min'], d['fresh_max'], d['exact'], flag))
print("onset <= 10M:", n_le)
# any periodic-but-zero-drift tails?
for d in rows:
    if d['highway'] == '0' and 'period' in d:
        print("ZERO-DRIFT periodic tail:", d)
