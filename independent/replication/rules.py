#!/usr/bin/env python3
# Enumerate rules of length 2..8 that start with R, contain an L, and are primitive.
import itertools

def primitive(w):
    n = len(w)
    for d in range(1, n):
        if n % d == 0 and w[:d] * (n // d) == w:
            return False
    return True

rules = []
for n in range(2, 9):
    for tail in itertools.product('LR', repeat=n - 1):
        w = 'R' + ''.join(tail)
        if 'L' in w and primitive(w):
            rules.append(w)
if __name__ == '__main__':
    import collections, sys
    cnt = collections.Counter(len(w) for w in rules)
    print("count by length:", dict(sorted(cnt.items())), "total:", len(rules), file=sys.stderr)
    print("\n".join(rules))
