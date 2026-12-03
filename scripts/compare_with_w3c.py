"""Compare rules.py with a saved copy of the WAI-ARIA 1.2 Recommendation and print every difference.

Usage (from the project folder):
    curl -s https://www.w3.org/TR/wai-aria-1.2/ -o /tmp/aria12.html
    PYTHONPATH=src python3 scripts/compare_with_w3c.py /tmp/aria12.html

Exit 0 when the tables match the document, 1 when there is a difference. The spec's HTML structure
(`<section class="role notoc" id=...>`, `role-abstract`, `role-required-properties`, `property-value`,
`value-name`) is what is parsed; another version of the document may need the patterns adjusted.
"""

from __future__ import annotations

import html
import re
import sys

from aria_attribute_validator import rules as R

# Required states a role inherits rather than declares in its own row.
INHERITED_REQUIRED = {"menuitemradio": {"aria-checked"}}


def _sections(text: str, kinds: str) -> dict[str, tuple[str, str]]:
    out: dict[str, tuple[str, str]] = {}
    for m in re.finditer(r'<section class="(' + kinds + r')[^"]*" id="([a-z0-9-]+)">', text):
        rest = text[m.end() :]
        nxt = re.search(r'<section class="(?:role|property|state)[^"]*" id=', rest)
        out[m.group(2)] = (m.group(1), rest[: nxt.start() if nxt else len(rest)])
    return out


def _table(name: str):
    # getattr keeps the script usable against older versions of rules.py that lack a table.
    return getattr(R, name, {})


def compare(text: str) -> list[str]:
    diffs: list[str] = []
    roles = _sections(text, "role")
    attrs = _sections(text, "property|state")
    abstract = {n for n, (_, b) in roles.items() if 'class="role-abstract">True' in b}
    concrete = set(roles) - abstract
    for name in sorted(concrete - R.ROLES):
        diffs.append(f"role {name}: in the spec, missing from ROLES")
    for name in sorted(R.ROLES - concrete):
        diffs.append(f"role {name}: in ROLES, not a concrete role in the spec")
    for name in sorted(abstract ^ R.ABSTRACT_ROLES):
        diffs.append(f"abstract role {name}: lists differ")

    spec_required: dict[str, set[str]] = {}
    for n, (_, b) in roles.items():
        m = re.search(r'class="role-required-properties">(.*?)</td>', b, re.DOTALL)
        if m:
            spec_required[n] = set(re.findall(r'href="#(aria-[a-z]+)"', m.group(1)))
    for n, extra in INHERITED_REQUIRED.items():
        spec_required.setdefault(n, set()).update(extra)
    for n in sorted(set(spec_required) | set(R.REQUIRED_STATES)):
        mine = set(R.REQUIRED_STATES.get(n, ()))
        if mine != spec_required.get(n, set()):
            diffs.append(f"required for {n}: spec {sorted(spec_required.get(n, set()))}, rules {sorted(mine)}")

    groups = {
        "true-false": R.BOOLEAN_ATTRS,
        "true-false-undefined": _table("BOOLEAN_UNDEFINED_ATTRS"),
        "tristate": R.TRISTATE_ATTRS,
        "idref": R.IDREF_ATTRS,
        "idref_list": R.IDLIST_ATTRS,
        "integer": R.INTEGER_ATTRS,
        "number": R.NUMBER_ATTRS,
        "string": R.STRING_ATTRS,
        "token": frozenset(R.TOKENS),
        "token_list": frozenset(_table("TOKEN_LISTS")),
    }
    for name in sorted(set(attrs) ^ R.KNOWN_ATTRS):
        diffs.append(f"attribute {name}: only in {'the spec' if name in attrs else 'KNOWN_ATTRS'}")
    for name, (_, body) in sorted(attrs.items()):
        m = re.search(r'class="(?:property|state)-value"><a href="#valuetype_([a-z_-]+)"', body)
        spec_type = m.group(1) if m else "?"
        mine = [t for t, members in groups.items() if name in members]
        if mine != [spec_type]:
            diffs.append(f"attribute {name}: spec type {spec_type}, rules {mine}")
        if spec_type in ("token", "token_list"):
            cells = re.findall(r'class="value-name" scope="row">(.*?)</th>', body, re.DOTALL)
            values = {re.sub(r"\s*\(default\)", "", html.unescape(re.sub("<[^>]+>", "", c))).strip() for c in cells}
            # A token-list default such as "additions text" is a combination, not a new token.
            values = {v for v in values if " " not in v}
            table = R.TOKENS.get(name) or _table("TOKEN_LISTS").get(name) or frozenset()
            if values != set(table):
                diffs.append(f"attribute {name}: spec tokens {sorted(values)}, rules {sorted(table)}")
        is_deprecated = 'deprecated notoc" id="' + name + '"' in text
        if is_deprecated != (name in _table("DEPRECATED_ATTRS")):
            diffs.append(
                f"attribute {name}: deprecated in spec {is_deprecated}, rules {name in _table('DEPRECATED_ATTRS')}"
            )
    return diffs


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[0], encoding="utf-8") as handle:
        text = handle.read()
    roles = _sections(text, "role")
    attrs = _sections(text, "property|state")
    diffs = compare(text)
    print(f"compared {len(roles)} roles and {len(attrs)} states and properties")
    for line in diffs:
        print(line)
    print(f"{len(diffs)} difference(s)")
    return 1 if diffs else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
