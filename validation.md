# Validation

Latest run (2026-12-03): a scratch copy of the project folder on Linux with Python 3.13.18, pytest 9.2.0, and ruff 0.17.6 in a fresh virtualenv, plus Python 3.11.3 and 3.12.3 for the suite. A separate fresh virtualenv ran the non-editable `pip install .` check. The earlier sections below record the runs at the time they were made.

## Commands Run

```bash
pytest -q
ruff check src tests
aria-attribute-validator examples/page.html        # saved to examples/expected-report.txt
```

## Input Used

`examples/page.html`: 16 lines with one seeded error on each of lines 5 to 15, and a correct native checkbox on line 16.

## Output Produced

- `pytest -q`: `14 passed` at first (the suite is now 29 tests; see the sections below). Tests cover a clean page, unknown and abstract and empty roles, the first role token only, unknown attributes, boolean and tristate values, integers and numbers, token values, ID references (single and lists), the checkbox requirement with the native exemption, the value check on a native checkbox, sorting by line, the golden report, a clean file exit 0, and an unreadable file exit 2.
- `ruff check src tests`: `All checks passed!`
- The report (`examples/expected-report.txt`) has `11 problems`, one for each seeded line.
- The installed command reproduces the golden report.

## Bugs and mistakes found during validation

- **A test expectation was wrong.** A redundant `role="checkbox"` on a native checkbox was expected to need `aria-checked`. The native checkbox supplies the state, so the validator is right. The test now expects no problem, and the limit is recorded in the README.
- **The golden test depended on the path.** The report prints the path as given, so an absolute path in the test did not match the committed file. The test now runs from the project folder with a relative path.

## Why the output is correct

Each seeded line produces exactly the rule it was written to test:

- line 5 `role="buton"`: not a role, so `unknown-role`.
- line 6 `role="widget"`: an abstract role, so `abstract-role`.
- line 7 `aria-labelledby` to a missing id: `missing-id`.
- line 8 `aria-checked="yes"` on a native checkbox: `invalid-value`, and no missing-state error because the native checkbox provides it.
- line 9 `role="checkbox"` on a `div` with no `aria-checked`: `missing-required-state`.
- line 10 `aria-valuenow="forty"`: `invalid-value` (a number is expected).
- line 11 `aria-level="0"`: `invalid-value` (at least 1).
- line 12 `aria-pressed="on"`: `invalid-value` (true, false, or mixed).
- line 13 `aria-describedby` with `hint2` missing: `missing-id`; `hint` exists, so it is not reported.
- line 14 `aria-colour`: `unknown-attribute`.
- line 15 `aria-live="sometimes"`: `invalid-value`.
- line 16 is a correct native checkbox with a redundant role, which is not reported (a limit, see README).

## Comparison with the W3C ARIA 1.2 Document (2026-11-24)

The WAI-ARIA 1.2 W3C Recommendation was downloaded from https://www.w3.org/TR/wai-aria-1.2/ (1,410,696 bytes) and compared with `rules.py` by the new `scripts/compare_with_w3c.py`. It parses each `<section class="role|property|state ...">`, the `role-abstract` and `role-required-properties` rows, each attribute's value type, the token value tables, and the `deprecated` class.

Against the original `rules.py` (from git `HEAD`):

```text
compared 94 roles and 48 states and properties
role banner: in the spec, missing from ROLES
required for combobox: spec ['aria-controls', 'aria-expanded'], rules []
required for heading: spec ['aria-level'], rules []
required for meter: spec ['aria-valuenow'], rules []
required for option: spec ['aria-selected'], rules []
required for scrollbar: spec ['aria-controls', 'aria-valuenow'], rules []
required for separator: spec ['aria-valuenow'], rules []
attribute aria-dropeffect: spec type token_list, rules ['token']
attribute aria-dropeffect: deprecated in spec True, rules False
attribute aria-expanded: spec type true-false-undefined, rules ['true-false']
attribute aria-grabbed: spec type true-false-undefined, rules ['true-false']
attribute aria-grabbed: deprecated in spec True, rules False
attribute aria-hidden: spec type true-false-undefined, rules ['true-false']
attribute aria-invalid: spec type token, rules []
attribute aria-invalid: spec tokens ['false', 'grammar', 'spelling', 'true'], rules []
attribute aria-orientation: spec tokens ['horizontal', 'undefined', 'vertical'], rules ['horizontal', 'vertical']
attribute aria-relevant: spec type token_list, rules ['token']
attribute aria-selected: spec type true-false-undefined, rules ['true-false']
18 difference(s)
```

The 82 concrete and 12 abstract role names, all 48 attribute names, and every other value type and token set already matched. Behaviour these differences caused: `role="banner"` was an `unknown-role` error; `aria-relevant="additions text"` was an `invalid-value` error; `aria-required="undefined"` and `aria-invalid="yes"` were accepted.

After the fixes:

```text
$ PYTHONPATH=src python3 scripts/compare_with_w3c.py <scratch>/aria12.html
compared 94 roles and 48 states and properties
0 difference(s)                                           (exit 0)
$ pytest -q
21 passed in 0.02s
$ ruff check src tests scripts
All checks passed!
$ ruff format --check src tests scripts
9 files already formatted
```

`menuitemradio` requiring `aria-checked` is kept: the spec row lists no required state of its own, but the role inherits it from `radio`; the script treats it as inherited. `examples/expected-report.txt` is unchanged (the CLI golden test passes). Seven new tests cover the fixes.

## Not Verified

- Per-role attribute support (which attributes each role allows); the comparison covers role names, attribute types, tokens, deprecations, and required states only.
- Real pages with script-set attributes.

## Python versions and documentation review (2026-11-24)

The suite was run with each interpreter on the validation machine, in separate virtualenvs:

```text
$ PYTHONPATH=src <venv-3.11>/bin/python -m pytest -q     # Python 3.11.18
21 passed in 0.06s
$ PYTHONPATH=src <venv-3.12>/bin/python -m pytest -q     # Python 3.12.3
21 passed in 0.05s
$ <venv-3.13>/bin/pytest -q                              # Python 3.13.18, pip install -e ".[dev]"
21 passed in 0.02s
$ ruff check src tests scripts
All checks passed!
$ ruff format --check src tests scripts
9 files already formatted
```

Behaviour checked by hand while correcting the docs: `--format json` is rejected by argparse (exit 2; there is no `--format` or `--out`); `role="button nonsense"`, `<button aria-hidden="true">`, and `<button role="button">` produce no problem. At that time an unreadable file also stopped the run, `-1` and non-plain-decimal numbers were rejected, and an ID list reported only its first missing id; those were fixed on 2026-12-03 (next section).

Status on 2026-11-24: 21 tests passing on Python 3.11.18, 3.12.3, and 3.13.18; lint and format clean; W3C comparison 0 differences.

## Pre-release review (2026-12-03)

Each defect below was reproduced on the unchanged code first, then fixed with a regression test.

| Defect | Before | After |
| --- | --- | --- |
| An unreadable file stopped the run | `examples/page.html nope.html examples/page.html` printed 11 problems, then exit 2 with no total; the third file was not checked | every other file is checked and the total is printed; exit 2 |
| `-1` rejected for an unknown size | `aria-setsize="-1"`, `aria-rowcount="-1"`, `aria-colcount="-1"` gave `invalid-value` | accepted (ARIA 1.2 allows `-1` when the total is unknown); `-2` is still invalid |
| Numbers had to be plain decimals | `aria-valuenow=".5"` and `aria-valuemin="1e2"` gave `invalid-value` | HTML floating-point syntax is accepted; `+1` and `1.` are still invalid |
| Non-ASCII digits accepted | `aria-level="٣"` (Arabic-Indic three) and `aria-valuenow="٣"` passed | `invalid-value` |
| Only the first missing id in a list | `aria-describedby="m1 m2"` reported `m1` only | one `missing-id` line per missing id (a repeated id is reported once) |
| Native checkbox/radio/range with another role | `<input type="checkbox" role="switch">`, `role="menuitemcheckbox"`, `<input type="radio" role="menuitemradio">`, `<input type="range" role="slider">` gave `missing-required-state`, contradicting the README's native exemption | exempt, as the native control supplies the state or value |
| A repeated attribute used the last value | `<div aria-hidden="true" aria-hidden="yes">` reported `yes`, which the browser ignores, and `aria-hidden="yes" aria-hidden="true"` passed | the first value is checked, as browsers use it |

Release test command, run in a scratch copy of the project:

```text
$ python3 -m venv .venv && . .venv/bin/activate && pip install -q -e ".[dev]" && pytest -q && ruff check src tests
.............................                                            [100%]
29 passed in 0.06s
All checks passed!
$ ruff check src tests scripts
All checks passed!
$ ruff format --check src tests scripts
9 files already formatted
$ PYTHONPATH=src <venv-3.12>/bin/python -m pytest -q     # Python 3.12.3
29 passed in 0.07s
$ PYTHONPATH=src <venv-3.11>/bin/python -m pytest -q     # Python 3.11.3
29 passed in 0.08s
```

W3C comparison against a fresh download of https://www.w3.org/TR/wai-aria-1.2/ (1,410,696 bytes, the same size as on 2026-11-24):

```text
$ PYTHONPATH=src python3 scripts/compare_with_w3c.py <scratch>/aria12.html
compared 94 roles and 48 states and properties
0 difference(s)                                           (exit 0)
```

`examples/expected-report.txt` is unchanged: the demo page has no ID list with two missing ids and none of the other changed cases, and both the editable and a non-editable `pip install .` reproduce it byte for byte. Eight new tests (six in `test_check.py`, two in `test_cli.py`) cover the fixes.

```text
$ aria-attribute-validator examples/page.html nope.html examples/page.html
... 11 problem lines for the first file
aria-attribute-validator: cannot read nope.html: [Errno 2] No such file or directory: 'nope.html'   (stderr)
... 11 problem lines for the third file
22 problems                                               (exit 2)
```

Left open as documented limits (scope, not defects): per-role attribute support, redundant roles, `aria-hidden` on focusable elements, fallback role tokens, script-set attributes, and whole-number ranges other than `aria-level` (see issues.md).
