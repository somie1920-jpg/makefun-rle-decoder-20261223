import os, sys

d = sys.stdin.buffer.read()
n = len(d)

if n < 64:
    # Tiny input: hand scan, no table/translate setup. A trailing
    # newline (or any non-letter) yields a zero count and adds b"".
    p = []
    a = p.append
    i = 0
    while i < n:
        c = d[i:i + 1]
        i += 1
        v = 0
        while i < n and 47 < d[i] < 58:
            v = v * 10 + d[i] - 48
            i += 1
        a(c * v)
    out = b"".join(p)
else:
    # Two C-level translate+split passes separate letters and counts.
    # Digits become spaces to isolate letters, and vice versa; split()
    # also drops a trailing newline.
    L = d.translate(bytes.maketrans(b"0123456789", b" " * 10)).split()
    C = d.translate(
        bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz", b" " * 26)
    ).split()
    if n < 32768:
        # Table setup (~1 ms) would not pay for itself at this size.
        out = b"".join(map(bytes.__mul__, L, map(int, C)))
    else:
        # One extra C-level mask pass (letters -> space, digits ->
        # '#') tells us the widest count up front: b"###" means some
        # count has 3+ digits. Checking this first avoids building
        # the table and joining almost the whole output only to hit
        # a KeyError on a late big count and redo everything
        # (measured ~44 ms saved on 200k pairs ending in one z500,
        # for ~2 ms of mask cost on a 500 KB input).
        mask = d.translate(
            bytes.maketrans(
                b"abcdefghijklmnopqrstuvwxyz0123456789",
                b" " * 26 + b"#" * 10,
            )
        )
        if b"###" in mask:
            out = b"".join(map(bytes.__mul__, L, map(int, C)))
        else:
            # Pre-decode every letter/count pair once (counts 0..9,
            # or 0..99 if any two-digit count exists), then each
            # pair is a single dict lookup on the rejoined token
            # (b"a12" -> b"aaaaaaaaaaaa"). This avoids int() parsing
            # and bytes multiplication per pair and, unlike a regex
            # tokeniser, needs no `re` import (~6 ms of interpreter
            # startup saved).
            T = {}
            for code in range(97, 123):
                letter = bytes((code,))
                prefix = chr(code)
                for count in range(100 if b"##" in mask else 10):
                    T[(prefix + str(count)).encode()] = letter * count
            try:
                out = b"".join(
                    map(T.__getitem__, map(bytes.__add__, L, C))
                )
            except KeyError:
                # Outside the table (e.g. a leading-zero count):
                # fall back to the plain multiply path.
                out = b"".join(map(bytes.__mul__, L, map(int, C)))

# Write all of stdout, looping on partial writes, then exit without
# interpreter shutdown work.
view = memoryview(out)
while view:
    view = view[os.write(1, view):]
os._exit(0)
