# envcheck

Catch missing or empty environment variables **before** deploy, not after.

Every project ships a `.env.example`. Every team eventually breaks a
deploy because someone's real `.env` is missing a key that was added
last week. `envcheck` compares the two files and fails loudly in CI
instead of at 3 a.m.

## Quick start

No dependencies. Python 3.10+.

```bash
git clone https://github.com/deruixai940-bit/envcheck.git

# In your project directory (.env vs .env.example):
python3 /path/to/envcheck/envcheck.py

# Explicit paths:
python3 envcheck.py --env .env.production --example .env.example

# Strict mode: also fail on empty values, extra keys and duplicates
python3 envcheck.py --strict

# Machine-readable report for CI tooling
python3 envcheck.py --format json
```

Example output:

```text
$ python3 envcheck.py --strict
envcheck: 2 problem(s) in .env:
  - missing: DATABASE_URL
  - empty: API_KEY
```

Exit codes: `0` = OK, `1` = problems found, `2` = file error — so it
drops straight into a CI step or a pre-commit hook:

```yaml
- name: Check environment template coverage
  run: python3 envcheck.py --env .env.example --example .env.example --strict
```

## What it checks

| Check | Default | `--strict` |
|---|---|---|
| Key in `.env.example` missing from `.env` | fail | fail |
| Key present but empty while the example has a value | report only | fail |
| Key in `.env` not listed in `.env.example` | report only | fail |
| Duplicate key definitions | report only | fail |

The parser handles comments, blank lines, `export KEY=value`, single and
double quotes, and inline comments after unquoted values.

## Why not just use a dotenv library?

Dotenv libraries *load* variables; they don't tell you a required one is
absent until your app crashes on it. envcheck is the missing lint step
for configuration: one file, no dependencies, readable in five minutes.

## Tests

```bash
python3 -m pytest test_envcheck.py -q
```

## License

MIT — see [LICENSE](LICENSE).
