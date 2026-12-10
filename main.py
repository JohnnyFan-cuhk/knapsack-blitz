import os
import sys


def solve_case(n, w, items):
    usable = [(wt, v) for wt, v in items if wt <= w]
    if not usable or w == 0:
        return 0
    if sum(wt for wt, _ in usable) <= w:
        return sum(v for _, v in usable)
    # choose method by the brief's bounds
    n_u = len(usable)
    if n_u <= 26:
        return _mitm(usable, w)
    tw = sum(wt for wt, _ in usable)
    tv = sum(v for _, v in usable)
    if n_u * (w + 1) <= 2_600_000:
        return _dp_weight(usable, w, tw)
    if n_u * (tv + 2) <= 2_600_000:
        return _dp_value(usable, w, tv)
    if n_u <= 34:
        return _mitm(usable, w)
    # every valid case meets one of the four bounds; if none triggered,
    # pick the smaller of the two DP tables
    if (w + 1) <= (tv + 2):
        return _dp_weight(usable, w, tw)
    return _dp_value(usable, w, tv)


def _dp_weight(usable, w, tw):
    # frontier dict: achievable weight -> best value; bounded by distinct sums
    best = {0: 0}
    get = best.get
    for wt, v in usable:
        if tw and wt * 2 > w and wt + (w - wt) > w:
            pass
        for pw, pv in list(best.items()):
            nw = pw + wt
            if nw <= w:
                nv = pv + v
                if get(nw, -1) < nv:
                    best[nw] = nv
    return max(best.values())


def _dp_value(usable, w, tv):
    # min weight to reach each value
    INF = w + 1
    minw = [INF] * (tv + 1)
    minw[0] = 0
    for wt, v in usable:
        if v == 0:
            continue
        if wt > w:
            continue
        for val in range(tv, v - 1, -1):
            c = minw[val - v]
            if c + wt < minw[val]:
                minw[val] = c + wt
    for val in range(tv, -1, -1):
        if minw[val] <= w:
            return val
    return 0


def _mitm(usable, w):
    a = usable[: len(usable) // 2]
    b = usable[len(usable) // 2:]

    def gen(arr):
        pairs = [(0, 0)]
        for wt, v in arr:
            pairs += [(pw + wt, pv + v) for pw, pv in pairs if pw + wt <= w]
        # prune dominated: sort by weight asc, keep strictly increasing value
        pairs.sort()
        out = []
        bestv = -1
        for pw, pv in pairs:
            if pv > bestv:
                out.append((pw, pv))
                bestv = pv
        return out

    la = gen(a)
    lb = gen(b)
    best = 0
    j = len(lb) - 1
    for pw, pv in la:
        while j >= 0 and pw + lb[j][0] > w:
            j -= 1
        if j < 0:
            break
        tot = pv + lb[j][1]
        if tot > best:
            best = tot
    return best


def main():
    d = os.environ.get("MF_IN", "/input")
    files = [f for f in os.listdir(d) if f.endswith(".in")]
    for f in files:
        data = open(os.path.join(d, f), "r", encoding="utf-8").read().split()
        it = iter(data)
        t = int(next(it))
        out = []
        for _ in range(t):
            n = int(next(it))
            w = int(next(it))
            items = []
            for _i in range(n):
                wt = int(next(it))
                v = int(next(it))
                items.append((wt, v))
            out.append(str(solve_case(n, w, items)))
        outdir = os.environ.get("MF_OUT", "/output")
        if not os.path.isdir(outdir):
            os.makedirs(outdir, exist_ok=True)
        name = f[:-3] + ".out"
        data_out = ("\n".join(out) + "\n").encode()
        with open(os.path.join(outdir, name), "wb") as fh:
            fh.write(data_out)


if __name__ == "__main__":
    main()
