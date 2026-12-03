# Backlog

- [x] Check the rule tables against the W3C ARIA 1.2 document, recording the version and date (W3C Recommendation at https://www.w3.org/TR/wai-aria-1.2/, fetched 2026-11-24; `scripts/compare_with_w3c.py`).
- [ ] Per-role support checks for attributes.
- [x] A deprecation warning for `aria-grabbed` and `aria-dropeffect` (`deprecated-attribute`).
- [ ] A JSON output mode (the planned `--format md|json` and `--out FILE` options were not built).
- [ ] Report `aria-hidden="true"` on focusable elements and their ancestors (from the original scope).
- [ ] Report redundant roles on native elements (for example `<button role="button">`) as informational (from the original scope).
- [ ] Validate fallback role tokens after the first.
- [x] Keep checking the remaining files when one cannot be read, and still print the total.
- [ ] Publish and tag `v0.1.0` (deferred until the repository is published).
