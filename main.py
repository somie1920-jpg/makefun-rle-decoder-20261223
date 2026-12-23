import os
import sys


def decode_rle(data):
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
        return b"".join(chunks)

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
        return b"".join(map(bytes.__mul__, letters, map(int, counts)))

    shape = data.translate(
        bytes.maketrans(
            b"abcdefghijklmnopqrstuvwxyz0123456789",
            b" " * 26 + b"#" * 10,
        )
    )
    if b"###" in shape:
        return b"".join(map(bytes.__mul__, letters, map(int, counts)))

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
        return b"".join(
            map(table.__getitem__, map(bytes.__add__, letters, counts))
        )
    except KeyError:
        return b"".join(map(bytes.__mul__, letters, map(int, counts)))


def process_file(input_path, output_path):
    with open(input_path, "rb") as source:
        encoded = source.read()
    decoded = decode_rle(encoded)
    with open(output_path, "wb") as destination:
        destination.write(decoded)


def main(argv):
    # Production contract: read /input/<id>.in and write /output/<id>.out.
    # Optional directory arguments exist only so the same code can be tested
    # against simulated input/output directories.
    input_dir = argv[1] if len(argv) > 1 else "/input"
    output_dir = argv[2] if len(argv) > 2 else "/output"

    os.makedirs(output_dir, exist_ok=True)
    with os.scandir(input_dir) as entries:
        for entry in entries:
            name = entry.name
            if not name.endswith(".in") or not entry.is_file():
                continue
            case_id = name[:-3]
            process_file(
                entry.path,
                os.path.join(output_dir, case_id + ".out"),
            )


if __name__ == "__main__":
    main(sys.argv)
