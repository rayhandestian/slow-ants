"""Enumerating distinct multi-colour ants.

Two rule strings give the same ant when one is the L/R mirror of the other
(the picture is reflected), and a string that repeats a shorter one (RLRL)
walks exactly like the shorter one (RL). We keep one string per class, the
one starting with R.
"""
from itertools import product

_SWAP = str.maketrans("LR", "RL")


def mirror(rule):
    return rule.translate(_SWAP)


def is_primitive(rule):
    n = len(rule)
    return not any(n % d == 0 and rule == rule[:d] * (n // d) for d in range(1, n))


def primitive_rules(n):
    out = []
    for rest in product("RL", repeat=n - 1):
        rule = "R" + "".join(rest)
        if is_primitive(rule):
            out.append(rule)
    return out


def cyclic_word(rule):
    """A canonical name for a rule up to rotation and exchange of L and R. Rules with the same name
    are the same ant, mirrored or not, started on grids that are uniform in different colours."""
    forms = []
    for w in (rule, mirror(rule)):
        forms += [w[k:] + w[:k] for k in range(len(w))]
    return min(forms)
