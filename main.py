"""Shortest Path Blitz — single-source shortest path queries.

Reads one case from /input/<id>.in (or $MAKEFUN_INPUT_DIR), writes the
answers to /output/<id>.out (or $MAKEFUN_OUTPUT_DIR). One Dijkstra run
per distinct query source, stopping as soon as every target of that
source is settled. Exact integer arithmetic throughout (path totals can
exceed 2**53). When every edge weight is small (max <= 64), Dial's
bucket algorithm replaces the heap: same answers, cheaper queue ops.
Python 3.13, standard library only.
"""

import os
import sys
from heapq import heappop, heappush
from itertools import batched, islice

INF = 10 ** 30


def main():
    argv = sys.argv
    if len(argv) >= 3:
        in_path = argv[1]
        out_path = argv[2]
    else:
        in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        name = sorted(os.listdir(in_dir))[0]
        in_path = os.path.join(in_dir, name)
        if name.endswith(".in"):
            name = name[:-3]
        out_path = os.path.join(out_dir, name + ".out")

    with open(in_path, "rb") as f:
        data = f.read()

    it = map(int, data.split())
    n = next(it)
    m = next(it)
    q = next(it)

    ans = [-1] * q

    # No edges: only s == t queries answer 0, the rest stay -1.
    if m == 0:
        for qi, (s, t) in enumerate(batched(islice(it, 2 * q), 2)):
            if s == t:
                ans[qi] = 0
        with open(out_path, "w") as f:
            f.write("\n".join(map(str, ans)))
            f.write("\n")
        return

    # Build adjacency: one list per node of (to, weight) pairs.
    # Track the largest weight: a small max unlocks Dial's buckets.
    adj = [[] for _ in range(n)]
    maxw = 0
    for u, v, w in batched(islice(it, 3 * m), 3):
        adj[u].append((v, w))
        if w > maxw:
            maxw = w

    # Group queries by source: source -> {target: [query indices]}.
    by_src = {}
    for qi, (s, t) in enumerate(batched(islice(it, 2 * q), 2)):
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)

    dist = [INF] * n
    tgtmark = [0] * n
    donemark = [0] * n
    mark = 0
    use_dial = maxw <= 64

    for s, tgt in by_src.items():
        mark += 1
        for t in tgt:
            tgtmark[t] = mark
        remaining = len(tgt)
        dist[s] = 0
        touched = [s]
        if use_dial:
            nb = maxw + 1
            buckets = [[] for _ in range(nb)]
            buckets[0].append(s)
            pending = 1
            cur = 0
            while remaining:
                b = buckets[cur % nb]
                while b:
                    u = b.pop()
                    pending -= 1
                    if donemark[u] == mark:
                        continue
                    donemark[u] = mark
                    if tgtmark[u] == mark:
                        for qi in tgt[u]:
                            ans[qi] = cur
                        remaining -= 1
                        if remaining == 0:
                            break
                    for v, w in adj[u]:
                        nd = cur + w
                        if nd < dist[v]:
                            dist[v] = nd
                            touched.append(v)
                            buckets[nd % nb].append(v)
                            pending += 1
                if remaining == 0:
                    break
                if pending == 0:
                    break
                nxt = -1
                for k in range(1, nb):
                    if buckets[(cur + k) % nb]:
                        nxt = k
                        break
                if nxt < 0:
                    break
                cur += nxt
        else:
            heap = [(0, s)]
            while heap:
                du, u = heappop(heap)
                if du != dist[u]:
                    continue
                if tgtmark[u] == mark:
                    for qi in tgt[u]:
                        ans[qi] = du
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = du + w
                    if nd < dist[v]:
                        dist[v] = nd
                        touched.append(v)
                        heappush(heap, (nd, v))
        for v in touched:
            dist[v] = INF

    with open(out_path, "w") as f:
        f.write("\n".join(map(str, ans)))
        f.write("\n")


if __name__ == "__main__":
    main()
