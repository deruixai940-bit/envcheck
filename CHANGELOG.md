# Changelog

## 0.1.0

- Initial release.
- Compare `.env` against `.env.example`: missing keys fail by default.
- `--strict` also fails on empty values, extra keys and duplicates.
- `--format json` for CI tooling; exit codes 0/1/2.
