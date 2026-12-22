# Tightloop RLE

A minimal, speed-first run-length encoder in Python 3.13.

Reads one line of lowercase ASCII letters from standard input and writes its
run-length encoding to standard output:

```text
$ echo aaabbc | python3 main.py
a3b2c1
```

## How it stays fast

Local benchmarks showed the obvious C-level tools lose on ordinary inputs:
importing `re` costs more CPU than encoding a hundred kilobytes by hand, and
`itertools.groupby` only wins on very long runs. So the encoder adapts:

- **Small inputs** run a tight byte loop with no imports beyond `sys`;
  singleton runs append the digit `1` directly instead of formatting a count.
- **Inputs of 1,000+ bytes** sample the first bytes to estimate the average
  run length, then pick either the singleton loop or a loop with a cached
  table of count strings for runs under 100.
- **Very large inputs (300,000+ bytes)** with long average runs switch to
  `itertools.groupby`, and at 1,000,000+ bytes with average runs of 32+ to a
  compiled `a+|b+|...|z+` regex scan, where the C scan finally repays its
  import cost many times over.

The estimate only chooses the algorithm; every path emits identical output,
verified against a reference implementation on empty, singleton, alternating,
random, and multi-megabyte long-run inputs.

## License

MIT, see `LICENSE`.
