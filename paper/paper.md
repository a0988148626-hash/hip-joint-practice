---
title: 'hip-joint-practice: Anterior-Pelvic-Plane Geometry for Acetabular Sphere Fitting on CTPelvic1K, and an Honest Account of Where It Fails'
tags:
  - Python
  - medical imaging
  - computed tomography
  - hip joint
  - image segmentation
  - surgical planning
authors:
  - name: 'Ryan Pan'
    affiliation: 1
affiliations:
  - index: 1
    name: Independent Researcher
date: 24 December 2026
bibliography: paper.bib
---

# Summary

`hip-joint-practice` is a small Python pipeline that takes the public
CTPelvic1K pelvis CT segmentation masks [@Liu2021] and estimates the
acetabulum's radius and opening-direction geometry relative to an
Anterior Pelvic Plane (APP) built from geometrically approximated
ASIS and pubic-tubercle landmarks. `src/landmarks.py` locates these
landmarks from mask geometry alone (no trained landmark detector) and
constructs a right-handed APP coordinate frame; `src/plan.py` fits a
sphere to the acetabular surface by linear least squares, derives an
opening-direction vector from the sphere centroid, and projects it into
the APP frame to define two project-specific angles,
`app_inclination` and `app_anteversion`. These are explicitly not the
same quantities as Murray's clinically standard radiographic
inclination/anteversion [@Murray1993], a distinction the software states
up front rather than leaving implicit, because no verified closed-form
conversion between the two reference frames was found during
development. `batch_run.py` runs this over all 117 real cases in the
CLINIC and CLINIC-metal subsets of CTPelvic1K and writes per-hip
radius and angle estimates to a CSV; `tools/summarize_results.py`
compares the angle estimates against published ranges for native
(non-replaced) acetabular orientation [@Stem2006].

# Statement of need

Pedicle-level and joint-level surgical planning geometry is usually
validated against a sub-structure ground truth (a surgeon-marked safe
corridor, an implant's as-planned orientation, or similar), but public CT
segmentation datasets frequently label only the containing bone, not the
anatomical sub-structure a planning algorithm actually needs to reason
about. CTPelvic1K labels the hip bones as single undivided structures,
with no acetabular-rim or sub-structure annotation. This software exists
to answer a concrete, useful question for anyone facing the same gap: can
a purely geometric pipeline (sphere fitting plus an anatomical reference
frame, no trained model) recover a clinically meaningful cup-orientation
estimate from a bone-level mask alone? The honestly reported answer is
no, not reliably, and the software documents exactly where and why,
rather than only publishing the cases where the geometry happened to look
reasonable. This is the same structural limitation this author's sister
project `spine_screw_practice` encountered and documented when it
abandoned a planned pedicle-safe-angle validation for the identical reason
(no sub-structure ground truth in the public segmentation labels); readers
and engineers facing this class of problem on other CT segmentation
datasets with the same coarse labeling can use this account to recognize
the ceiling earlier instead of rediscovering it independently.

# State of the field

CTPelvic1K [@Liu2021] is a public pelvis CT segmentation benchmark; its
CLINIC and CLINIC-metal subsets (103 and 14 cases respectively) are the
only two of its seven constituent sub-datasets whose source CT images, not
only their segmentation masks, are released under the same CC BY 4.0 grant
as the annotations, which is why this project restricts itself to exactly
those 117 cases. Acetabular cup orientation is extensively studied in the
arthroplasty literature using radiographic or fluoroscopic measurement
conventions established by Murray [@Murray1993], and native (non-replaced)
acetabular orientation on CT has been characterized directly, for example
by Stem et al. [@Stem2006], whose reported 90% ranges (31-46 degrees
inclination, 14-31 degrees anteversion) this project uses as a plausibility
check. Commercial CT-based hip planning systems such as Stryker's MAKO
build patient-specific 3D models from pre-operative CT to plan cup
orientation and leg-length/offset, but are proprietary and not
independently benchmarkable; CTPelvic1K's masks additionally have no
femur label, so leg-length and offset planning (part of a real MAKO-style
workflow) is outside what this dataset can support at all, a scope
limitation stated here rather than discovered by a reader partway through
the code. To the author's knowledge, no small open package documents, on
public CT pelvis masks, both a from-scratch APP-based cup-geometry pipeline
and a transparent account of the specific sub-structure-annotation ceiling
that limits its reliability.

# Software design

`src/landmarks.py` identifies ASIS as the most-anterior point in the
superior 25% (by z) of each hip-bone mask, and the pubic tubercle as the
most-anterior point in the inferior 22% within 28mm of the midline defined
by the two ASIS points, then builds a right-handed APP frame
(`anterior_pelvic_plane`). `src/plan.py` erodes the hip-bone mask to its
surface voxels, seeds a region in the bone's mid-40-75% height range at
its most lateral point, fits a sphere to the surrounding 38mm of surface
points by linear least squares (`fit_sphere`), derives an opening-direction
vector from the centroid-to-center line (`cup_axis_from_sphere`), and
projects it into the APP frame (`app_angles`). `tests/test_plan.py`
validates the sphere fit and opening-direction logic against synthetic
sphere-with-a-cap-removed point clouds (cosine similarity > 0.95 to the
known ground-truth direction), confirming the geometry itself is correct
in isolation; `tests/test_landmarks.py` is a regression test added after a
real bug was found and fixed during development — the APP frame
construction built its coordinate axes with the cross product in the wrong
order, and a subsequent "safety check" that flipped the resulting
superior-axis sign, without re-deriving the anterior-axis from the
corrected superior axis, silently reversed the anterior-posterior direction
a second time, so the function appeared to validate its own output while
returning a frame with the wrong handedness. The test asserts, from
canonical landmark positions, that the returned frame's three axes point
in the anatomically correct directions and satisfy the right-hand rule,
specifically to catch this class of bug again. `tools/summarize_results.py`
computes descriptive statistics per subset and side and reports the
fraction of estimates within the Stem et al. [@Stem2006] plausibility
range alongside the fraction with the wrong sign entirely.

# Research impact statement

This software has not yet been cited in, or used by, external published
work; it is a newly released, solo-developed project and this statement
makes no claim to the contrary. Its contribution is a documented negative
result, not a working clinical measurement: over all 117 real cases, the
acetabular radius estimate is stable and plausible (21.1-21.4mm, SD
approximately 1mm, consistent across subsets and sides), but the angle
estimates are not reliable — 55.6% of inclination estimates have the wrong
sign entirely (only 3.8% fall within the Stem et al. plausibility range),
and 42.7% of anteversion estimates have the wrong sign (9.4% within range).
A real coordinate-frame bug was found and fixed during development (see
Software design), and fixing it changed the anteversion estimate's average
sign to the theoretically expected one while leaving the inclination
estimate's systematic sign error unresolved — both the bug and this
asymmetric outcome are reported in full rather than smoothed over. The
author explicitly declined to patch the inclination formula's sign to
match the literature range, since doing so without a principled geometric
justification would not be honest; the negative result and the specific
sub-structure-annotation ceiling behind it (documented in the Statement of
need) are offered as the paper's actual contribution.

# AI usage disclosure

This software's implementation, its documentation, and this paper were
developed with substantial assistance from Claude (Anthropic), used
through the Claude Code agent across multiple development sessions. All
AI-assisted code was executed against the real CTPelvic1K CLINIC/
CLINIC-metal data rather than accepted on inspection alone, and the
headline numerical claims in this paper (the radius and angle statistics,
and the wrong-sign/in-range fractions) were produced by rerunning the full
117-case batch during the preparation of this submission, not copied from
an earlier, unverified run. The coordinate-frame bug described in Software
design was caught by comparing the pre-fix and post-fix batch outputs
against each other and against the literature plausibility ranges, not by
code review alone. The author takes full responsibility for the
correctness of the released code and of the results reported here.

# Acknowledgements

We thank the creators and maintainers of CTPelvic1K for making a
licensing-clean subset of pelvis CT data with segmentation masks openly
available for exactly this kind of independent, reproducible geometry
work.

# References
