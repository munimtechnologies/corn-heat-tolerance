# Note 0.9.0-fix (2026-12-04): a grading-code bug fixed before any data were read

By MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name. CC BY 4.0.

Step 0.9.0 ([PREREG-DRY.md](../PREREG-DRY.md)) was run on 2026-12-04 at about 07:20Z on MV2's
Inspiron computer. It stopped at its own unit-test step, before `dryheat.py` loaded any yield or
weather data and before any model was fitted.

**Cause.** In `grade_dry`, the line that sets `g["gates_passed"]` came after the `if` chain that
reads it, so the function raises `KeyError: 'gates_passed'` on every call, and `test_grade` fails.
The Inspiron's test log was not copied back; the bug was found afterwards by reading the code
(the published `dryheat.py` at v0.14.1 has the same line order), and it explains the stop.

**Fix.** That one assignment now comes before the reading. Nothing else in the grading changed:
the gates (GD1, GD2: at least 200 dry and 200 wet counties in the balanced panel), the five
predictions DY1-DY5, their thresholds and the mechanical reading rules are word for word those
of PREREG-DRY.md. One regression test was added (`test_grade_gate_wet_only`). No data value from
this step has been seen by anyone, so no new pre-registration is needed; the run is re-filed as
`dryheat-v2`.
