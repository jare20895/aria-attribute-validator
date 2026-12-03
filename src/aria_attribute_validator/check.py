"""Read an HTML file, collect its elements, and report ARIA problems with line numbers."""

from __future__ import annotations

import re
from dataclasses import dataclass
from html.parser import HTMLParser

from .rules import (
    ABSTRACT_ROLES,
    BOOLEAN_ATTRS,
    BOOLEAN_OR_UNDEFINED,
    BOOLEAN_STATES,
    BOOLEAN_UNDEFINED_ATTRS,
    DEPRECATED_ATTRS,
    FOCUSABLE_ONLY,
    IDLIST_ATTRS,
    IDREF_ATTRS,
    INTEGER_ATTRS,
    KNOWN_ATTRS,
    NATIVE_EXEMPT,
    NUMBER_ATTRS,
    REQUIRED_STATES,
    ROLES,
    TOKEN_LISTS,
    TOKENS,
    TRISTATE,
    TRISTATE_ATTRS,
    UNKNOWN_SIZE_ATTRS,
)

# HTML's valid floating-point number and valid integer, ASCII digits only: "-2.5", ".5", "1e2", and "-1" are valid;
# "+1", "1.", and non-ASCII digits are not.
_NUMBER = re.compile(r"-?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:[eE][-+]?[0-9]+)?")
_INTEGER = re.compile(r"-?[0-9]+")


@dataclass(frozen=True)
class Element:
    tag: str
    attrs: dict[str, str]
    line: int


@dataclass(frozen=True)
class Problem:
    line: int
    rule: str
    message: str


class _Collector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.elements: list[Element] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        line, _ = self.getpos()
        values: dict[str, str] = {}
        for name, value in attrs:
            # A repeated attribute is ignored by browsers: the first one is the one that counts.
            values.setdefault(name.lower(), value if value is not None else "")
        self.elements.append(Element(tag.lower(), values, line))


def _ids(elements: list[Element]) -> set[str]:
    return {e.attrs["id"] for e in elements if e.attrs.get("id")}


def check(html: str) -> list[Problem]:
    collector = _Collector()
    collector.feed(html)
    elements = collector.elements
    known_ids = _ids(elements)
    problems: list[Problem] = []
    for el in elements:
        problems.extend(_check_element(el, known_ids))
    return sorted(problems, key=lambda p: (p.line, p.rule, p.message))


def _check_element(el: Element, known_ids: set[str]) -> list[Problem]:
    out: list[Problem] = []
    role_value = el.attrs.get("role")
    roles: list[str] = []
    if role_value is not None:
        # The first token is the role the browser uses; fallbacks after it are allowed.
        tokens = role_value.split()
        if not tokens:
            out.append(Problem(el.line, "empty-role", "role is empty"))
        else:
            roles = tokens
            first = tokens[0].lower()
            if first in ABSTRACT_ROLES:
                out.append(Problem(el.line, "abstract-role", f'role "{first}" is abstract and must not be used'))
            elif first not in ROLES:
                out.append(Problem(el.line, "unknown-role", f'role "{tokens[0]}" is not a WAI-ARIA 1.2 role'))
    for name, value in el.attrs.items():
        if not name.startswith("aria-"):
            continue
        if name not in KNOWN_ATTRS:
            out.append(Problem(el.line, "unknown-attribute", f'"{name}" is not a WAI-ARIA 1.2 attribute'))
            continue
        if name in DEPRECATED_ATTRS:
            out.append(Problem(el.line, "deprecated-attribute", f'"{name}" is deprecated in WAI-ARIA 1.2'))
        out.extend(_check_value(el, name, value, known_ids))
    primary = roles[0].lower() if roles else None
    if primary in FOCUSABLE_ONLY and not _focusable(el):
        primary = None
    if primary in REQUIRED_STATES and not _native_exempt(el, primary):
        for state in sorted(REQUIRED_STATES[primary]):
            if state not in el.attrs:
                out.append(Problem(el.line, "missing-required-state", f'role "{primary}" requires {state}'))
    return out


def _native_exempt(el: Element, role: str) -> bool:
    for tag, attr, value in NATIVE_EXEMPT.get(role, ()):
        if el.tag == tag and (attr is None or el.attrs.get(attr, "").lower() == value):
            return True
    return False


def _focusable(el: Element) -> bool:
    tabindex = el.attrs.get("tabindex")
    return tabindex is not None and tabindex.strip() != "-1"


def _check_value(el: Element, name: str, value: str, known_ids: set[str]) -> list[Problem]:
    v = value.strip()
    if name in BOOLEAN_ATTRS:
        if v.lower() not in BOOLEAN_STATES:
            return [Problem(el.line, "invalid-value", f'{name} must be true or false, not "{value}"')]
    elif name in BOOLEAN_UNDEFINED_ATTRS:
        if v.lower() not in BOOLEAN_OR_UNDEFINED:
            return [Problem(el.line, "invalid-value", f'{name} must be true, false, or undefined, not "{value}"')]
    elif name in TRISTATE_ATTRS:
        if v.lower() not in TRISTATE:
            return [Problem(el.line, "invalid-value", f'{name} must be true, false, or mixed, not "{value}"')]
    elif name in TOKENS:
        if v.lower() not in TOKENS[name]:
            allowed = ", ".join(sorted(TOKENS[name]))
            return [Problem(el.line, "invalid-value", f'{name} must be one of {allowed}, not "{value}"')]
    elif name in TOKEN_LISTS:
        parts = v.lower().split()
        if not parts or any(part not in TOKEN_LISTS[name] for part in parts):
            allowed = ", ".join(sorted(TOKEN_LISTS[name]))
            return [Problem(el.line, "invalid-value", f'{name} must be one or more of {allowed}, not "{value}"')]
    elif name in INTEGER_ATTRS:
        if name == "aria-level":
            if not _INTEGER.fullmatch(v) or int(v) < 1:
                return [
                    Problem(el.line, "invalid-value", f'{name} must be a whole number of at least 1, not "{value}"')
                ]
        elif name in UNKNOWN_SIZE_ATTRS:
            if not _INTEGER.fullmatch(v) or int(v) < -1:
                return [
                    Problem(el.line, "invalid-value", f'{name} must be a whole number, or -1 if unknown, not "{value}"')
                ]
        elif not _INTEGER.fullmatch(v) or int(v) < 0:
            return [Problem(el.line, "invalid-value", f'{name} must be a whole number, not "{value}"')]
    elif name in NUMBER_ATTRS:
        if not _NUMBER.fullmatch(v):
            return [Problem(el.line, "invalid-value", f'{name} must be a number, not "{value}"')]
    elif name in IDREF_ATTRS:
        if v and v not in known_ids:
            return [Problem(el.line, "missing-id", f'{name} refers to id "{v}", which is not in this page')]
    elif name in IDLIST_ATTRS:
        missing = dict.fromkeys(part for part in v.split() if part not in known_ids)
        return [
            Problem(el.line, "missing-id", f'{name} refers to id "{m}", which is not in this page') for m in missing
        ]
    return []
