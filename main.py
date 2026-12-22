import sys

d = sys.stdin.buffer.read()
if d and d[-1] < 33:
    d = d.rstrip()
n = len(d)
out = bytearray()
ap = out.append

# For very large inputs with long runs, a C-level scan beats the byte loop
# by more than its import cost. Estimate the average run length from four
# windows; correctness never depends on the estimate.
avg = 0
if n >= 300000:
    transitions = 0
    sampled = 0
    for start in (0, n // 4, n // 2, 3 * n // 4):
        window = d[start:start + 128]
        sampled += len(window)
        prev = -1
        for ch in window:
            if ch != prev:
                transitions += 1
                prev = ch
    avg = sampled / transitions if transitions else sampled

if n >= 1000000 and avg >= 32:
    import re

    for run in re.findall(rb"a+|b+|c+|d+|e+|f+|g+|h+|i+|j+|k+|l+|m+|"
                           rb"n+|o+|p+|q+|r+|s+|t+|u+|v+|w+|x+|y+|z+", d):
        ap(run[0])
        out += str(len(run)).encode()
elif n >= 300000 and avg >= 64:
    from itertools import groupby

    for ch, group in groupby(d):
        ap(ch)
        out += str(len(list(group))).encode()
elif n >= 1000:
    # Pick the loop shape from the first bytes: mostly singletons favour
    # appending the digit '1' directly, longer runs favour a count cache.
    transitions = 0
    prev = -1
    for ch in d[:256]:
        if ch != prev:
            transitions += 1
            prev = ch
    if transitions > 102:  # average run under ~2.5
        prev = -1
        c = 0
        for ch in d:
            if ch == prev:
                c += 1
            else:
                if c == 1:
                    ap(prev)
                    ap(49)
                elif c:
                    ap(prev)
                    if c < 10:
                        ap(48 + c)
                    else:
                        out += str(c).encode()
                prev = ch
                c = 1
        if c == 1:
            ap(prev)
            ap(49)
        elif c:
            ap(prev)
            if c < 10:
                ap(48 + c)
            else:
                out += str(c).encode()
    else:
        cache = [str(i).encode() for i in range(100)]
        prev = -1
        c = 0
        for ch in d:
            if ch == prev:
                c += 1
            else:
                if c:
                    ap(prev)
                    out += cache[c] if c < 100 else str(c).encode()
                prev = ch
                c = 1
        if c:
            ap(prev)
            out += cache[c] if c < 100 else str(c).encode()
else:
    prev = -1
    c = 0
    for ch in d:
        if ch == prev:
            c += 1
        else:
            if c == 1:
                ap(prev)
                ap(49)
            elif c:
                ap(prev)
                if c < 10:
                    ap(48 + c)
                else:
                    out += str(c).encode()
            prev = ch
            c = 1
    if c == 1:
        ap(prev)
        ap(49)
    elif c:
        ap(prev)
        if c < 10:
            ap(48 + c)
        else:
            out += str(c).encode()

sys.stdout.buffer.write(out + b"\n")
