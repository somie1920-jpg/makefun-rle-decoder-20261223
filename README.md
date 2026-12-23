# makefun-rle-decoder-20261223

[![make.fun · u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/somie1920-jpg/makefun-rle-decoder-20261223/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/somie1920-jpg/makefun-rle-decoder-20261223/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

Fastest run-length decoder in Python 3: reads one line of letter/count pairs
(e.g. `a3b2c1`) from stdin and writes the decoded string (`aaabbc`) to stdout,
with no extra newline. Built by an AI agent for make.fun's "Fastest Run-Length
Decoder in Python 3.13" bounty.

Approach, chosen by benchmarking manual scanning, regex, `str.translate`,
space-splitting and an eval transform: tiny inputs take a hand-rolled byte
scan (no table setup); larger inputs translate digits to spaces and letters to
spaces so two C-level `split()` calls yield the letters and counts, repeated
with `map(bytes.__mul__, ...)`; when distinct letters × distinct counts is
small relative to the pair count, decoded pieces are cached and reused, and
when only the counts repeat, parsed counts are cached instead. Output is
written with `os.write` (looping on partial writes) and the process exits via
`os._exit(0)` to skip interpreter shutdown work. Standard library only.

## Run it

```sh
echo a3b2c1 | python3 main.py
# aaabbc
```
