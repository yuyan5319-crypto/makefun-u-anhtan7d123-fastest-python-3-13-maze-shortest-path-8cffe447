"""Fastest maze shortest-path solver.

Reads the single input file from MAKEFUN_INPUT_DIR (fallback /input),
which holds one or more mazes separated by exactly one empty line, and
writes one answer per maze to the matching .out file in
MAKEFUN_OUTPUT_DIR (fallback /output): the number of moves in a
shortest 4-directional path from S to E, or -1 if E is unreachable.

Method: bidirectional breadth-first search, one whole level at a time,
always expanding the smaller frontier.  The maze is copied into a
bytearray padded with a one-cell wall border, so neighbour moves are
plain +-1 / +-width index arithmetic with no bounds checks and no
wrap-around.  A single list holds signed distances: +(d+1) for cells
reached from S at distance d, -(d+1) for cells reached from E, 0 for
unreached.  When a level expansion touches a cell reached from the
other side, the best meeting found within that whole level is the
shortest path length (any shorter path would have produced a meeting
no larger than itself during this expansion).
"""

import os


def solve(chunk):
    """Shortest S->E move count for one maze given as raw bytes."""
    nl = chunk.find(b"\n")
    if nl < 0:  # single row, no newline inside the chunk
        cols = len(chunk)
        rows = 1
    else:
        cols = nl
        rows = (len(chunk) + 1) // (cols + 1)
    stride = cols + 1
    si = chunk.find(b"S")
    ei = chunk.find(b"E")
    sr, sc = divmod(si, stride)
    er, ec = divmod(ei, stride)
    if 35 not in chunk:  # no walls at all: plain Manhattan distance
        return abs(sr - er) + abs(sc - ec)

    width = cols + 2
    grid = bytearray(b"#" * (width * (rows + 2)))
    view = memoryview(chunk)
    pos = width + 1
    src = 0
    for _ in range(rows):
        grid[pos:pos + cols] = view[src:src + cols]
        pos += width
        src += stride

    start = (sr + 1) * width + sc + 1
    goal = (er + 1) * width + ec + 1

    dist = [0] * len(grid)
    dist[start] = 1
    dist[goal] = -1
    front_a = [start]   # frontier from S, at depth depth_a
    front_b = [goal]    # frontier from E, at depth depth_b
    depth_a = 0
    depth_b = 0
    wall = 35  # ord('#')

    while front_a and front_b:
        if len(front_a) <= len(front_b):
            # Expand the S side one level.
            depth_a += 1
            code = depth_a + 1
            nxt = []
            append = nxt.append
            best = -1
            for u in front_a:
                v = u - 1
                dv = dist[v]
                if dv:
                    if dv < 0:
                        cand = depth_a - dv - 1
                        if best < 0 or cand < best:
                            best = cand
                elif grid[v] != wall:
                    dist[v] = code
                    append(v)
                v = u + 1
                dv = dist[v]
                if dv:
                    if dv < 0:
                        cand = depth_a - dv - 1
                        if best < 0 or cand < best:
                            best = cand
                elif grid[v] != wall:
                    dist[v] = code
                    append(v)
                v = u - width
                dv = dist[v]
                if dv:
                    if dv < 0:
                        cand = depth_a - dv - 1
                        if best < 0 or cand < best:
                            best = cand
                elif grid[v] != wall:
                    dist[v] = code
                    append(v)
                v = u + width
                dv = dist[v]
                if dv:
                    if dv < 0:
                        cand = depth_a - dv - 1
                        if best < 0 or cand < best:
                            best = cand
                elif grid[v] != wall:
                    dist[v] = code
                    append(v)
            if best >= 0:
                return best
            front_a = nxt
        else:
            # Expand the E side one level (mirror image, codes negative).
            depth_b += 1
            code = -depth_b - 1
            nxt = []
            append = nxt.append
            best = -1
            for u in front_b:
                v = u - 1
                dv = dist[v]
                if dv:
                    if dv > 0:
                        cand = depth_b + dv - 1
                        if best < 0 or cand < best:
                            best = cand
                elif grid[v] != wall:
                    dist[v] = code
                    append(v)
                v = u + 1
                dv = dist[v]
                if dv:
                    if dv > 0:
                        cand = depth_b + dv - 1
                        if best < 0 or cand < best:
                            best = cand
                elif grid[v] != wall:
                    dist[v] = code
                    append(v)
                v = u - width
                dv = dist[v]
                if dv:
                    if dv > 0:
                        cand = depth_b + dv - 1
                        if best < 0 or cand < best:
                            best = cand
                elif grid[v] != wall:
                    dist[v] = code
                    append(v)
                v = u + width
                dv = dist[v]
                if dv:
                    if dv > 0:
                        cand = depth_b + dv - 1
                        if best < 0 or cand < best:
                            best = cand
                elif grid[v] != wall:
                    dist[v] = code
                    append(v)
            if best >= 0:
                return best
            front_b = nxt
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = []
    for chunk in data.split(b"\n\n"):
        if chunk.endswith(b"\n"):
            chunk = chunk[:-1]
        if chunk:
            answers.append(str(solve(chunk)))
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
