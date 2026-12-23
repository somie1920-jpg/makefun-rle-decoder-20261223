import os, sys
d = sys.stdin.buffer.read()
if len(d) < 20:
    p = []
    a = p.append
    i = 0
    n = len(d)
    while i < n:
        c = d[i:i + 1]
        i += 1
        v = 0
        while i < n and 47 < d[i] < 58:
            v = v * 10 + d[i] - 48
            i += 1
        a(c * v)
else:
    L = d.translate(bytes.maketrans(b'0123456789', b' ' * 10)).split()
    C = d.translate(bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b' ' * 26)).split()
    if len(d) > 2000 and len(set(L)) * len(U := set(C)) * 16 < len(C):
        P = list(zip(L, C))
        K = {q: q[0] * int(q[1]) for q in set(P)}
        p = list(map(K.__getitem__, P))
    elif len(d) > 2000 and len(U) * 16 < len(C):
        K = {q: int(q) for q in U}
        p = list(map(bytes.__mul__, L, map(K.__getitem__, C)))
    else:
        p = list(map(bytes.__mul__, L, map(int, C)))
if len(p) > 16:
    p = [b''.join(p)]
for q in p:
    n = os.write(1, q)
    if n < len(q):
        v = memoryview(q)[n:]
        while v:
            v = v[os.write(1, v):]
os._exit(0)
