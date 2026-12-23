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


def _input_files(input_dir):
    """Return sorted .in file paths in input_dir, or [] if absent/empty."""
    try:
        with os.scandir(input_dir) as entries:
            paths = [
                entry.path
                for entry in entries
                if entry.name.endswith(".in") and entry.is_file()
            ]
    except (FileNotFoundError, NotADirectoryError, PermissionError):
        return []
    paths.sort()
    return paths


def main(argv):
    # Dual contract:
    # 1. File mode: if the input directory exists and contains .in files,
    #    process each /input/<id>.in -> /output/<id>.out (no stdout output).
    #    Optional argv[1]/argv[2] override the directories, for testing
    #    against simulated input/output directories.
    # 2. Stdin mode: otherwise (no-arg run with /input absent or empty),
    #    read stdin bytes, decode, and write stdout with no trailing newline.
    #    Example: a3b2c1 -> aaabbc
    input_dir = argv[1] if len(argv) > 1 else "/input"
    output_dir = argv[2] if len(argv) > 2 else "/output"

    input_files = _input_files(input_dir)
    if input_files:
        os.makedirs(output_dir, exist_ok=True)
        for input_path in input_files:
            name = os.path.basename(input_path)
            case_id = name[:-3]
            process_file(
                input_path,
                os.path.join(output_dir, case_id + ".out"),
            )
        return

    # Strip only trailing CR/LF: encoded data is [a-z0-9], so a final
    # newline from the harness/terminal is framing, not payload. This
    # also keeps the large-input fast paths' length math exact.
    data = sys.stdin.buffer.read().rstrip(b"\r\n")
    if data:
        sys.stdout.buffer.write(decode_rle(data))
        sys.stdout.buffer.flush()


if __name__ == "__main__":
    main(sys.argv)
