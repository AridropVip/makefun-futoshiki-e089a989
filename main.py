"""Futoshiki solver: bitmask domains with most-constrained-cell search.

Each puzzle is an N x N Latin square (N = 4..8) with K inequality
constraints grid[r1][c1] < grid[r2][c2] and a unique solution.
Row/column occupancy is tracked as bitmasks; the search always
branches on the empty cell with the fewest legal values, where a
value is legal when it is unused in its row and column and does
not already break an inequality against a filled neighbour (or
make one unsatisfiable against the neighbour's remaining range).
"""

import glob
import os
import sys


def solve_one(n, grid, ineq):
    less = [[[] for _ in range(n)] for _ in range(n)]   # cells above me
    greater = [[[] for _ in range(n)] for _ in range(n)]  # cells below me
    for r1, c1, r2, c2 in ineq:
        greater[r1][c1].append((r2, c2))
        less[r2][c2].append((r1, c1))
    row_used = [0] * n
    col_used = [0] * n
    empties = []
    for r in range(n):
        for c in range(n):
            v = grid[r][c]
            if v:
                row_used[r] |= 1 << v
                col_used[c] |= 1 << v
            else:
                empties.append((r, c))
    full = (1 << (n + 1)) - 2  # bits 1..n

    def candidates(r, c):
        mask = full & ~row_used[r] & ~col_used[c]
        lo, hi = 1, n
        for r2, c2 in less[r][c]:
            if grid[r2][c2]:
                lo = max(lo, grid[r2][c2] + 1)
            else:
                lo = max(lo, 2)
        for r2, c2 in greater[r][c]:
            if grid[r2][c2]:
                hi = min(hi, grid[r2][c2] - 1)
            else:
                hi = min(hi, n - 1)
        if lo > hi:
            return 0
        return mask & (((1 << (hi + 1)) - 1) ^ ((1 << lo) - 1))

    def search(left):
        if not left:
            return True
        best_i, best_mask, best_count = -1, 0, n + 1
        for i, (r, c) in enumerate(left):
            mask = candidates(r, c)
            count = mask.bit_count()
            if count == 0:
                return False
            if count < best_count:
                best_i, best_mask, best_count = i, mask, count
                if count == 1:
                    break
        r, c = left[best_i]
        rest = left[:best_i] + left[best_i + 1:]
        mask = best_mask
        while mask:
            bit = mask & -mask
            mask ^= bit
            v = bit.bit_length() - 1
            grid[r][c] = v
            row_used[r] |= bit
            col_used[c] |= bit
            if search(rest):
                return True
            row_used[r] &= ~bit
            col_used[c] &= ~bit
            grid[r][c] = 0
        return False

    search(empties)
    return grid


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n, k = nums[pos], nums[pos + 1]
        pos += 2
        grid = []
        for _ in range(n):
            grid.append(nums[pos:pos + n])
            pos += n
        ineq = []
        for _ in range(k):
            ineq.append(tuple(nums[pos:pos + 4]))
            pos += 4
        solved = solve_one(n, grid, ineq)
        out_lines.extend(" ".join(map(str, row)) for row in solved)
    return "\n".join(out_lines) + "\n"


def main():
    inputs = sorted(glob.glob("/input/*.in"))
    if inputs:
        src = inputs[0]
        stem = os.path.splitext(os.path.basename(src))[0]
        with open(src, encoding="utf-8") as fh:
            answer = solve(fh.read())
        os.makedirs("/output", exist_ok=True)
        with open(f"/output/{stem}.out", "w", encoding="utf-8") as fh:
            fh.write(answer)
    else:
        sys.stdout.write(solve(sys.stdin.read()))


if __name__ == "__main__":
    main()
