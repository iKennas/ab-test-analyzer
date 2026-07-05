# ab-test-analyzer

Compare two conversion variants with a two-proportion z-test. Feed visitor and conversion counts, get a p-value and a plain-English ship-or-wait recommendation.

Built to answer "did B actually beat A?" without opening a spreadsheet or Stats 101 notes.

## Run

```bash
pip install -e ".[dev]"
ab-test --conversions-a 100 --visitors-a 10000 --conversions-b 150 --visitors-b 10000
```

JSON output for scripts:

```bash
ab-test --conversions-a 100 --visitors-a 10000 --conversions-b 150 --visitors-b 10000 --json
```

## How it works

Uses pooled-proportion standard error and a normal approximation for the two-tailed p-value. No scipy dependency — just `math.erf`.

| Input | Meaning |
|-------|---------|
| `--conversions-a/b` | Number of conversions per variant |
| `--visitors-a/b` | Total visitors (denominator) |
| `--alpha` | Significance threshold (default 0.05) |

## Layout

```
src/ab_test_analyzer/
  analyzer.py    z-test + recommendation text
  cli.py         argparse entry point
tests/
```

## Tests

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT — see [LICENSE](LICENSE).
