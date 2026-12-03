# Issues

Open known limits. Fixed defects are recorded in validation.md.

- [ ] Attributes are not checked against the roles that support them (for example `aria-checked` on a button is accepted).
- [ ] Redundant roles on native elements are not reported. Reproduce: `<button role="button">x</button>` gives `0 problems`.
- [ ] Only static files are checked. Attributes set by script are not seen.
- [ ] `aria-hidden="true"` on a focusable element or its ancestor is not reported (planned in the original scope, not built). Reproduce: `<button aria-hidden="true">x</button>` gives `0 problems`.
- [ ] Only the first role token is validated. Reproduce: `<div role="button nonsense">` gives `0 problems`; `nonsense` is never checked.
- [ ] Whole-number ranges are checked only as "not negative" (with `-1` allowed for an unknown `aria-setsize`, `aria-rowcount`, or `aria-colcount`) and "at least 1" for `aria-level`. Reproduce: `<div role="row" aria-rowindex="0">` gives `0 problems`, although ARIA 1.2 requires `aria-rowindex`, `aria-colindex`, and `aria-colspan` to be at least 1.
