import os


def cover_size(n, adj):
    """Exact minimum vertex cover size for one graph.

    adj[v] is a bitmask of neighbours.  Vertices of degree at most
    one can always be placed in a maximum independent set together
    with the removal of their only neighbour, so they are reduced
    first.  The remaining graph is solved as a maximum clique in
    the complement graph with a greedy-colouring branch and bound
    (bitset colour sort); the cover is what is left outside a
    maximum independent set.
    """
    mask = (1 << n) - 1
    taken = 0
    while True:
        rest = mask
        leaf = -1
        while rest:
            low = rest & -rest
            v = low.bit_length() - 1
            rest ^= low
            neighbours = adj[v] & mask
            if neighbours & (neighbours - 1) == 0:
                leaf = v
                break
        if leaf < 0:
            break
        taken += 1
        mask &= ~(1 << leaf)
        mask &= ~(adj[leaf] & mask)
    if not mask:
        return n - taken
    if taken:
        # Relabel the surviving vertices densely.
        verts = [v for v in range(n) if (mask >> v) & 1]
        pos = {v: i for i, v in enumerate(verts)}
        sub = [0] * len(verts)
        for i, v in enumerate(verts):
            bits = adj[v] & mask
            row = 0
            while bits:
                low = bits & -bits
                row |= 1 << pos[low.bit_length() - 1]
                bits ^= low
            sub[i] = row
        inner = cover_size(len(verts), sub)
        return n - taken - (len(verts) - inner)
    full = (1 << n) - 1
    comp = [full & ~adj[v] & ~(1 << v) for v in range(n)]
    best = 0

    def expand(candidates, depth):
        nonlocal best
        verts = []
        colours = []
        uncoloured = candidates
        colour = 0
        while uncoloured:
            colour += 1
            avail = uncoloured
            while avail:
                low = avail & -avail
                v = low.bit_length() - 1
                verts.append(v)
                colours.append(colour)
                uncoloured &= ~low
                avail &= ~low
                avail &= ~comp[v]
        for i in range(len(verts) - 1, -1, -1):
            if depth + colours[i] <= best:
                return
            v = verts[i]
            candidates &= ~(1 << v)
            nxt = candidates & comp[v]
            if nxt:
                expand(nxt, depth + 1)
            elif depth + 1 > best:
                best = depth + 1

    expand(full, 0)
    return n - best


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = list(map(int, fh.read().split()))
    answers = []
    idx = 1
    for _ in range(data[0]):
        n = data[idx]
        m = data[idx + 1]
        idx += 2
        adj = [0] * n
        for _ in range(m):
            u = data[idx]
            v = data[idx + 1]
            idx += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        answers.append(str(cover_size(n, adj)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
