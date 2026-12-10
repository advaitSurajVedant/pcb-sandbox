"""E610 pick: keep the better of a v74 route and a fanout route by opens, shorts, new rule errors.
Ties keep the first. Result dicts: opens, shorts, new_err (rule errors not in the input board)."""


def pick_key(r):
    return (r["opens"], r["shorts"], r["new_err"])


def pick(first, second):
    """'first' if it is clean or not worse than second, else 'second'."""
    if pick_key(first) == (0, 0, 0):
        return "v74"
    return "v75" if pick_key(second) < pick_key(first) else "v74"
