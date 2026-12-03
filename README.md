# aria-attribute-validator

`aria-attribute-validator` checks the ARIA in static HTML files. It reports roles that do not exist or must not be used, `aria-*` attributes that do not exist, values that do not fit the attribute's type, ID references to elements that are not on the page, and states a role requires but the element does not have.

## Safe Public Boundary

Reads local HTML files. It loads no scripts, fetches no URLs, and renders nothing. It is an automated aid: it finds markup errors, not whether a screen reader announces a control correctly. Test with assistive technology before relying on a page.

## Install

```bash
pip install .
# or, for development
pip install -e ".[dev]"
```

Requires Python 3.11 or later. No runtime dependencies: HTML is read with the standard library's `html.parser`. The tests pass on Python 3.11.3, 3.12.3, and 3.13.18.

## Usage

```bash
aria-attribute-validator page.html other.html
```

Demo, from the project folder:

```bash
aria-attribute-validator examples/page.html   # examples/expected-report.txt is this output
```

Each problem is printed as `file:line: rule: message`, sorted by line within each file, followed by a count of all problems. Output is plain text on stdout only; there is no `--format` or `--out` option (redirect stdout to save it). The only options are `--help` and `--version`.

Files are read as UTF-8. ID references are resolved within the same file only. When an attribute is repeated on one element, the first value is checked, as a browser uses it.

## What it checks

| Rule | Example |
| --- | --- |
| `unknown-role` | `role="buton"` |
| `abstract-role` | `role="widget"` (abstract roles must not be used) |
| `empty-role` | `role=""` |
| `unknown-attribute` | `aria-colour` |
| `invalid-value` | `aria-pressed="on"`, `aria-level="0"`, `aria-valuenow="forty"`, `aria-live="sometimes"`, `aria-required="undefined"` (true/false attributes do not take `undefined`; `aria-hidden`, `aria-expanded`, and `aria-selected` do), `aria-relevant="additions sometimes"` (token lists take one or more tokens), `aria-setsize="-2"` (whole numbers must not be negative, except `-1` for an unknown `aria-setsize`, `aria-rowcount`, or `aria-colcount`) |
| `missing-id` | `aria-labelledby`, `aria-describedby`, `aria-controls`, `aria-owns`, `aria-flowto`, `aria-activedescendant`, `aria-errormessage`, or `aria-details` naming an `id` that is not in the file (for a list, each missing `id` is reported on its own line) |
| `deprecated-attribute` | `aria-grabbed` or `aria-dropeffect` (deprecated in ARIA 1.2; the value is still checked) |
| `missing-required-state` | `role="checkbox"` with no `aria-checked`, or `role="slider"` with no `aria-valuenow` |

Required states follow the ARIA 1.2 role tables: `aria-checked` for checkbox, radio, switch, menuitemcheckbox, and menuitemradio; `aria-valuenow` for slider, meter, scrollbar, and a focusable separator (one with a `tabindex` other than `-1`); `aria-controls` and `aria-expanded` for combobox; `aria-controls` for scrollbar; `aria-level` for heading; `aria-selected` for option.

Native elements are exempt where they already provide the value: `<input type="checkbox">` (including with `role="switch"` or `role="menuitemcheckbox"`) and `<input type="radio">` (including with `role="menuitemradio"`) need no `aria-checked`, `<h1>` to `<h6>` need no `aria-level`, `<option>` needs no `aria-selected`, and `<meter>` and `<input type="range">` need no `aria-valuenow`.

Numbers (`aria-valuenow`, `aria-valuemin`, `aria-valuemax`) follow HTML's floating-point syntax, so `-2.5`, `.5`, and `1e2` are valid and `+1` and `1.` are not.

## Exit Codes

| Code | Meaning |
| --- | --- |
| 0 | No problems. |
| 1 | At least one problem. |
| 2 | At least one file cannot be read (missing, or not UTF-8). |

A file that cannot be read is reported on stderr and skipped; the remaining files are still checked and the total line is still printed. Exit code 2 takes precedence over 1.

## Limits

- The rules are written from the WAI-ARIA 1.2 specification, not generated from it. They were compared with the W3C Recommendation by `scripts/compare_with_w3c.py` on 2026-11-24 (0 differences after fixes) and again on 2026-12-03 (0 differences). Run the script again against the current document before relying on a result for a compliance decision:

  ```bash
  curl -s https://www.w3.org/TR/wai-aria-1.2/ -o /tmp/aria12.html
  PYTHONPATH=src python3 scripts/compare_with_w3c.py /tmp/aria12.html
  ```
- Only the first role token is checked: fallback roles after it are not validated (`role="button nonsense"` passes), and required states come from the first role only.
- Attributes are not checked against the roles that support them (there is no per-role allowed or prohibited attribute table), so `aria-checked` on a button passes.
- `aria-hidden="true"` on a focusable element (or its ancestor) is not reported.
- Whole-number ranges beyond "not negative" are checked only for `aria-level` (at least 1): `aria-posinset="0"` or `aria-colindex="0"` passes.
- Redundant roles on native elements (for example `role="checkbox"` on a checkbox) are not reported.
- Files are parsed as static HTML. JavaScript that changes attributes at run time is not seen.

## Non-goals

- Testing with assistive technology, or deciding whether a name is good.
- Fixing the markup.

## Development

```bash
pip install -e ".[dev]"
pytest -q
ruff check src tests scripts
```

See [validation.md](validation.md) for the executed evidence, [issues.md](issues.md) for known defects, and [backlog.md](backlog.md) for planned work.
