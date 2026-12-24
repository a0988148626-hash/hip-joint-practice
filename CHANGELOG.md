# Changelog

This file summarizes the project's milestones. The detailed narrative,
including negative results and known limitations for each step, lives in
`README.md`; this file is a navigational index into that history, not a
replacement for it.

## v1 — Initial pipeline: acetabular cup-axis geometry estimation (2026-12)

- Verified the CTPelvic1K dataset's licensing directly against the live
  Zenodo record and its Hugging Face mirror's dataset-card audit notes,
  rather than trusting the paper's or a mirror's license label alone.
  Found that the Zenodo CC BY 4.0 grant only fully covers the CLINIC /
  CLINIC-metal sub-datasets (117 cases, images + masks); the other five
  sub-datasets' source CT images carry their own, sometimes more
  restrictive, upstream licenses. Scoped this project to CLINIC /
  CLINIC-metal only.
- Built `src/landmarks.py` (ASIS / pubic-tubercle geometric heuristics,
  Anterior Pelvic Plane frame construction) and `src/plan.py`
  (hip-bone surface extraction, acetabular-region seeding, least-squares
  sphere fit, cup-opening-direction estimate, APP-relative angle
  projection).
- Added `tests/test_plan.py` and `tests/test_landmarks.py`, validating
  the sphere fit, cup-axis direction, and APP frame orientation on
  synthetic geometry with known ground truth.
- Ran the full pipeline on all 117 real CLINIC/CLINIC-metal cases. The
  first run produced systematically wrong-signed, high-variance
  inclination/anteversion angles; traced to a cross-product ordering bug
  in `anterior_pelvic_plane` that silently flipped the anterior-pointing
  axis after an earlier sign correction. Fixed, added a regression test
  (`tests/test_landmarks.py`), and re-ran.
- After that fix, anteversion came out with the expected (literature-
  matching) positive sign on average, but inclination remained negative
  on average. Considered flipping the inclination formula's sign to
  match literature, but rejected that fix as unprincipled -- the
  negation is the only choice consistent with this project's own stated
  angle definitions, so a sign that only "works" after dropping it is
  evidence the cup-axis estimate doesn't reliably point in the
  anatomically expected direction, not evidence of a second code bug.
  Documented the real numbers as-is: 55.6% of hip sides have a
  wrong-signed inclination, only 3.8% fall in the literature-cited
  31-46 degree range. Cup-radius estimation is stable and plausible
  (~21.4mm, std ~1mm) across all 117 cases; the angle (opening
  direction) estimate is not reliable -- the same category of
  limitation `spine_screw_practice` hit with its pedicle safe-zone
  check: no acetabular-substructure ground truth exists in this
  dataset, so a purely geometric heuristic hits a ceiling. See README
  for the full honest account and literature citations.
- Added `reports/results_explainer.html`, a learning-oriented write-up
  with interactive charts of the real batch results (radius histogram,
  inclination/anteversion histograms against literature bands, and the
  wrong-sign/out-of-range/in-range breakdown), plus a schematic diagram
  of the APP frame and cup-axis geometry. Same style as the
  `spine_screw_practice` / `disc-herniation-practice` sister projects'
  explainer articles.
- Added `.github/workflows/tests.yml` (pytest on push/PR to `main`),
  matching the sister projects' CI setup.
- Added `CONTRIBUTING.md`.
- Added a JOSS submission draft (`paper/paper.md`, `paper/paper.bib`),
  scoped honestly as a documented negative result (see README's "誠實評估"
  section) rather than a working clinical measurement: the acetabular
  radius estimate is stable, but the inclination/anteversion angle
  estimates are not reliable, and the paper says so directly rather than
  downplaying it. Same six-months-of-public-history blocker applies
  before actual submission is possible, same as the other projects in
  this series.
- Fixed a real bug in `reports/results_explainer.html`: it called
  `fetch('hip_results.json')`, but that JSON file had never been
  committed, so all four charts silently failed to render for anyone
  who downloaded the file and opened it directly in a browser, exactly
  as the README instructs. Found while preparing a consolidated report
  across all four sister projects; reproduced and verified the fix with
  a real `file://` load, not just by reading the code. Fixed by
  embedding the same dataset inline as a JS variable, matching the
  pattern already used correctly in `spine_screw_practice` /
  `disc-herniation-practice`.
