# Contributing

This started as a solo learning project (see `README.md` for the full,
honest development history, including the APP coordinate-frame bug and the
negative result on angle estimation) and is maintained by a single author,
but issues and pull requests from anyone are welcome.

## Reporting a bug or requesting a feature

Please open a GitHub issue. Useful things to include:

- what you ran (the exact `batch_run.py` / `tools/summarize_results.py`
  command, or the test that failed)
- what you expected vs. what happened
- your Python version

If you hit implausible inclination/anteversion numbers, see the README's
"誠實評估" (honest assessment) section first — the angle estimate is
already documented as unreliable (55.6% wrong-signed inclination), so that
may be the known limitation rather than a new bug. A surprising cup-radius
result, on the other hand, would be worth reporting, since that estimate
is documented as stable across all 117 cases.

## Making a change

1. Fork the repository and create a branch from `main`.
2. Install dependencies: `pip install -r requirements.txt`.
3. Run `pytest tests/ -v` and make sure everything passes before and after
   your change.
4. If you change behaviour in `src/`, add or update a test under `tests/`
   covering it — `tests/test_landmarks.py`'s APP-frame-orientation test
   exists specifically because a real coordinate-frame bug slipped past
   the original code once; new geometry changes should get the same kind
   of direct, assertion-based regression test, not just a visual check.
5. If you change a documented result or limitation, update the relevant
   section of `README.md` rather than deleting the surrounding
   discussion — this project's documentation style is to keep a running,
   honest record of what changed and why (including negative results),
   not just the current numbers.
6. Open a pull request describing what changed and, if relevant, why.

## Code style

Plain, readable Python; no particular style tool is enforced yet. Comments
in this codebase are mostly in Traditional Chinese, explaining *why* a
design choice was made (not restating what the code already says); feel
free to write new comments in English or Chinese.

## License

By contributing, you agree that your contribution will be licensed under
this project's MIT license (see `LICENSE`).
