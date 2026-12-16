"""Fastest multi-source shortest paths over up to 32 directed road maps.

Strategy, tuned against the public practice test plus synthetic maps shaped
like the hidden categories (dense, chains, grids, zero-weight, largest):

- Parse every integer at once with map(int, data.split()).
- Pack each road into one int.  Normally w << 13 | v (node ids fit in 13
  bits); on dense maps (many parallel roads) v << 20 | w measured faster.
- Small integer weights (max road length <= 64: grids, zero-length maps)
  run Dial's bucket Dijkstra over a circular bucket array, with a bitmask
  of the non-empty buckets so a long empty distance gap is jumped in one
  step instead of scanned.
- Everything else runs Dijkstra over a binary heap of packed entries
  (distance << 13 | node), using the standard library's C heap accelerator
  directly so no Python module has to be compiled on every run.
- Count and distance-sum accumulate as nodes settle, so there is no final
  scan over all nodes.
"""

import os

try:
    from _heapq import heappop, heappush
except ImportError:  # pragma: no cover - _heapq ships with CPython
    from heapq import heappop, heappush


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = ""
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()

    nums = list(map(int, data.split()))
    push = heappush
    pop = heappop
    out = []
    i = 1
    for _ in range(nums[0]):
        n, m, s = nums[i], nums[i + 1], nums[i + 2]
        i += 3
        hubs = nums[i:i + s]
        i += s
        if m == 0:
            out.append(f"{s} 0")
            continue
        if s == n:
            i += 3 * m
            out.append(f"{n} 0")
            continue
        us = nums[i:i + 3 * m:3]
        vs = nums[i + 1:i + 3 * m:3]
        ws = nums[i + 2:i + 3 * m:3]
        i += 3 * m
        adj = [[] for _ in range(n)]
        max_w = max(ws)
        dense = m > 12 * n
        if dense:
            for u, v, w in zip(us, vs, ws):
                adj[u].append(v << 20 | w)
        else:
            for u, v, w in zip(us, vs, ws):
                adj[u].append(w << 13 | v)
        dist = [1 << 62] * n
        count = 0
        total = 0
        if max_w <= 64:
            # Dial's algorithm: queued distances lie within [cur, cur+max_w],
            # so max_w+1 circular buckets suffice.  The bitmask tracks which
            # buckets hold nodes, letting cur jump over empty distances.
            width = max_w + 1
            buckets = [[] for _ in range(width)]
            bits = [1 << j for j in range(width)]
            mask = 1
            for h in hubs:
                dist[h] = 0
                buckets[0].append(h)
            queued = s
            cur = 0
            idx = 0
            while queued:
                bucket = buckets[idx]
                if not bucket:
                    rotated = (mask >> idx) | (mask << (width - idx))
                    step = (rotated & -rotated).bit_length() - 1
                    cur += step
                    idx += step
                    if idx >= width:
                        idx -= width
                    bucket = buckets[idx]
                mask &= ~bits[idx]
                while bucket:
                    u = bucket.pop()
                    queued -= 1
                    if dist[u] != cur:
                        continue
                    count += 1
                    total += cur
                    if count == n:
                        # Every node has settled; remaining bucket
                        # entries are stale duplicates.  Zeroing the
                        # queue count ends the outer loop after this
                        # bucket instead of draining them one by one.
                        queued = 0
                        break
                    if dense:
                        for e in adj[u]:
                            w = e & 1048575
                            nd = cur + w
                            v = e >> 20
                            if nd < dist[v]:
                                dist[v] = nd
                                j = idx + w
                                if j >= width:
                                    j -= width
                                target = buckets[j]
                                if not target:
                                    mask |= bits[j]
                                target.append(v)
                                queued += 1
                    else:
                        for e in adj[u]:
                            w = e >> 13
                            nd = cur + w
                            v = e & 8191
                            if nd < dist[v]:
                                dist[v] = nd
                                j = idx + w
                                if j >= width:
                                    j -= width
                                target = buckets[j]
                                if not target:
                                    mask |= bits[j]
                                target.append(v)
                                queued += 1
                cur += 1
                idx += 1
                if idx == width:
                    idx = 0
        else:
            pq = []
            for h in hubs:
                dist[h] = 0
                push(pq, h)
            if dense:
                while pq:
                    e = pop(pq)
                    u = e & 8191
                    d = e >> 13
                    if d != dist[u]:
                        continue
                    count += 1
                    total += d
                    if count == n:
                        # Every node has settled; whatever stale entries
                        # remain in the heap can only be discarded, so
                        # stop instead of popping them all.
                        break
                    for e2 in adj[u]:
                        nd = d + (e2 & 1048575)
                        v = e2 >> 20
                        if nd < dist[v]:
                            dist[v] = nd
                            push(pq, (nd << 13) | v)
            else:
                while pq:
                    e = pop(pq)
                    u = e & 8191
                    d = e >> 13
                    if d != dist[u]:
                        continue
                    count += 1
                    total += d
                    if count == n:
                        # Same early exit as the dense branch above:
                        # no unsettled node is left to improve.
                        break
                    for e2 in adj[u]:
                        nd = d + (e2 >> 13)
                        v = e2 & 8191
                        if nd < dist[v]:
                            dist[v] = nd
                            push(pq, (nd << 13) | v)
        out.append(f"{count} {total}")

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(("\n".join(out) + "\n").encode())


if __name__ == "__main__":
    main()
