import os
import sys

# Peers (same row/column) and units, cached per grid size N.
_CACHE = {}


def _layout(n):
    got = _CACHE.get(n)
    if got is not None:
        return got
    peers = []
    for r in range(n):
        for c in range(n):
            peers.append(tuple(
                [r * n + k for k in range(n) if k != c] +
                [k * n + c for k in range(n) if k != r]))
    units = ([tuple(r * n + c for c in range(n)) for r in range(n)] +
             [tuple(r * n + c for r in range(n)) for c in range(n)])
    got = (peers, units)
    _CACHE[n] = got
    return got


def _propagate(dom, stack, peers, greater, lesser, full):
    """Queue-driven arc consistency. dom[i] is a bitmask of values 1..N
    (bit v-1). Returns False on a contradiction.

    - a singleton value leaves its row and column;
    - a < b trims a to below max(b) and b to above min(a), which is full
      arc consistency for an inequality and carries bounds through
      still-empty cells.
    """
    in_queue = bytearray(len(dom))
    for i in stack:
        in_queue[i] = 1
    push = stack.append
    pop = stack.pop
    while stack:
        i = pop()
        in_queue[i] = 0
        d = dom[i]
        if not d:
            return False
        if d & (d - 1) == 0:  # singleton: remove from peers
            nd = ~d
            for p in peers[i]:
                if dom[p] & d:
                    dom[p] &= nd
                    if not dom[p]:
                        return False
                    if not in_queue[p]:
                        in_queue[p] = 1
                        push(p)
        # i < b  =>  b > min(i)
        keep = full ^ ((d & -d) * 2 - 1)  # bits above the lowest set bit
        for b in greater[i]:
            if dom[b] & ~keep:
                dom[b] &= keep
                if not dom[b]:
                    return False
                if not in_queue[b]:
                    in_queue[b] = 1
                    push(b)
        # a < i  =>  a < max(i)
        keep = (1 << (d.bit_length() - 1)) - 1  # bits below highest set bit
        for a in lesser[i]:
            if dom[a] & ~keep:
                dom[a] &= keep
                if not dom[a]:
                    return False
                if not in_queue[a]:
                    in_queue[a] = 1
                    push(a)
    return True


def _hidden_singles(dom, units, n):
    """Assign any value that fits in only one cell of a row/column.
    Returns a stack of changed cells, or None if nothing changed.
    A value fitting nowhere is left for propagation to expose via the
    empty domain it forces only when assigned; here it returns [-1]."""
    changed = []
    for unit in units:
        once = 0   # values seen in exactly one cell so far
        twice = 0  # values seen in two or more cells
        for i in unit:
            d = dom[i]
            twice |= once & d
            once |= d
        singles = once & ~twice
        if not singles:
            continue
        for i in unit:
            hit = dom[i] & singles
            if hit and dom[i] != hit:
                if hit & (hit - 1):
                    return [-1]  # two forced values in one cell: impossible
                dom[i] = hit
                changed.append(i)
    return changed or None


def _solve(dom, stack, peers, units, greater, lesser, full, n):
    while True:
        if not _propagate(dom, stack, peers, greater, lesser, full):
            return None
        # Most-constrained cell (fewest values left, > 1).
        best = -1
        best_count = n + 1
        for i, d in enumerate(dom):
            c = d.bit_count()
            if 1 < c < best_count:
                best_count = c
                best = i
                if c == 2:
                    break
        if best < 0:
            return dom  # every cell is a singleton
        changed = _hidden_singles(dom, units, n)
        if changed is not None:
            if changed[0] < 0:
                return None
            stack = changed
            continue
        break
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        child = dom[:]
        child[best] = bit
        got = _solve(child, [best], peers, units, greater, lesser, full, n)
        if got is not None:
            return got
    return None


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        nums = list(map(int, f.read().split()))
    it = iter(nums)
    t = next(it, 0)
    out = []
    for _ in range(t):
        n = next(it)
        k = next(it)
        full = (1 << n) - 1
        dom = [full] * (n * n)
        stack = []
        for i in range(n * n):
            v = next(it)
            if v:
                dom[i] = 1 << (v - 1)
                stack.append(i)
        greater = [[] for _ in range(n * n)]  # greater[a]: cells b with a < b
        lesser = [[] for _ in range(n * n)]   # lesser[b]: cells a with a < b
        for _ in range(k):
            a = next(it) * n + next(it)
            b = next(it) * n + next(it)
            greater[a].append(b)
            lesser[b].append(a)
            stack.append(a)
            stack.append(b)
        peers, units = _layout(n)
        sol = _solve(dom, stack, peers, units, greater, lesser, full, n)
        for r in range(n):
            out.append(" ".join(str(sol[r * n + c].bit_length())
                                 for c in range(n)))
    with open("/output/" + name[:-3] + ".out", "w") as f:
        f.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    main()
