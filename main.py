import os
import sys

data = sys.stdin.buffer.read()
size = len(data)

if size < 64:
    chunks = []
    pos = 0
    while pos < size:
        symbol = data[pos:pos + 1]
        pos += 1
        repeat = 0
        while pos < size:
            digit = data[pos]
            if digit < 48 or digit > 57:
                break
            repeat = repeat * 10 + digit - 48
            pos += 1
        if repeat:
            chunks.append(symbol * repeat)
    result = b"".join(chunks)
else:
    letters = data.translate(
        bytes.maketrans(b"0123456789", b"          ")
    ).split()
    counts = data.translate(
        bytes.maketrans(
            b"abcdefghijklmnopqrstuvwxyz",
            b"                          ",
        )
    ).split()

    if size < 32768:
        result = b"".join(
            map(bytes.__mul__, letters, map(int, counts))
        )
    else:
        shape = data.translate(
            bytes.maketrans(
                b"abcdefghijklmnopqrstuvwxyz0123456789",
                b" " * 26 + b"#" * 10,
            )
        )
        if b"###" in shape:
            result = b"".join(
                map(bytes.__mul__, letters, map(int, counts))
            )
        else:
            trailing = 2 if data.endswith(b"\r\n") else data.endswith(b"\n")
            digit_chars = size - len(letters) - trailing
            limit = 100 if digit_chars > len(letters) else 10
            count_tokens = [str(value).encode() for value in range(limit)]
            alphabet = [bytes((code,)) for code in range(97, 123)]
            table = {
                letter + token: letter * value
                for letter in alphabet
                for value, token in enumerate(count_tokens)
            }
            try:
                result = b"".join(
                    map(
                        table.__getitem__,
                        map(bytes.__add__, letters, counts),
                    )
                )
            except KeyError:
                result = b"".join(
                    map(bytes.__mul__, letters, map(int, counts))
                )

pending = memoryview(result)
while pending:
    pending = pending[os.write(1, pending):]
os._exit(0)
