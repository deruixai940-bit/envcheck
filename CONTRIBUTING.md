# Contributing

Thanks for your interest in envcheck.

- Keep it dependency-free: Python standard library only.
- Add or update tests in `test_envcheck.py` for any behavior change.
- Run `python3 -m pytest test_envcheck.py -q` before opening a PR.
- Bug reports: include the smallest `.env` / `.env.example` pair that
  reproduces the issue (with secrets removed).
