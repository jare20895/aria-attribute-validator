"""WAI-ARIA 1.2 rules: roles, attribute names and value types, and states a role requires.

These tables were written from the ARIA 1.2 specification and are not generated from it. On 2026-11-24 they were
compared, by a script, with the W3C Recommendation (https://www.w3.org/TR/wai-aria-1.2/): the role list, abstract
roles, attribute names, value types, token values, and each role's declared required states and properties. See
validation.md for the comparison and the differences that were fixed.
"""

from __future__ import annotations

# Concrete roles (not abstract). Abstract roles are listed separately because authors must not use them.
ROLES = frozenset(
    [
        "alert",
        "alertdialog",
        "application",
        "article",
        "banner",
        "blockquote",
        "button",
        "caption",
        "cell",
        "checkbox",
        "code",
        "columnheader",
        "combobox",
        "complementary",
        "contentinfo",
        "definition",
        "deletion",
        "dialog",
        "directory",
        "document",
        "emphasis",
        "feed",
        "figure",
        "form",
        "generic",
        "grid",
        "gridcell",
        "group",
        "heading",
        "img",
        "insertion",
        "link",
        "list",
        "listbox",
        "listitem",
        "log",
        "main",
        "marquee",
        "math",
        "menu",
        "menubar",
        "menuitem",
        "menuitemcheckbox",
        "menuitemradio",
        "meter",
        "navigation",
        "none",
        "note",
        "option",
        "paragraph",
        "presentation",
        "progressbar",
        "radio",
        "radiogroup",
        "region",
        "row",
        "rowgroup",
        "rowheader",
        "scrollbar",
        "search",
        "searchbox",
        "separator",
        "slider",
        "spinbutton",
        "status",
        "strong",
        "subscript",
        "superscript",
        "switch",
        "tab",
        "table",
        "tablist",
        "tabpanel",
        "term",
        "textbox",
        "time",
        "timer",
        "toolbar",
        "tooltip",
        "tree",
        "treegrid",
        "treeitem",
    ]
)
ABSTRACT_ROLES = frozenset(
    [
        "command",
        "composite",
        "input",
        "landmark",
        "range",
        "roletype",
        "section",
        "sectionhead",
        "select",
        "structure",
        "widget",
        "window",
    ]
)

BOOLEAN_STATES = frozenset({"true", "false"})
BOOLEAN_OR_UNDEFINED = frozenset({"true", "false", "undefined"})
TRISTATE = frozenset({"true", "false", "mixed"})
TOKENS: dict[str, frozenset[str]] = {
    "aria-autocomplete": frozenset({"inline", "list", "both", "none"}),
    "aria-haspopup": frozenset({"false", "true", "menu", "listbox", "tree", "grid", "dialog"}),
    "aria-live": frozenset({"off", "polite", "assertive"}),
    "aria-orientation": frozenset({"horizontal", "vertical", "undefined"}),
    "aria-invalid": frozenset({"grammar", "false", "spelling", "true"}),
    "aria-sort": frozenset({"ascending", "descending", "none", "other"}),
    "aria-current": frozenset({"page", "step", "location", "date", "time", "true", "false"}),
}
# Token lists: one or more of the tokens, separated by spaces (the default of aria-relevant is "additions text").
TOKEN_LISTS: dict[str, frozenset[str]] = {
    "aria-dropeffect": frozenset({"copy", "execute", "link", "move", "none", "popup"}),
    "aria-relevant": frozenset({"additions", "removals", "text", "all"}),
}
# true/false attributes. `undefined` is not a value for these.
BOOLEAN_ATTRS = frozenset(
    {
        "aria-atomic",
        "aria-busy",
        "aria-disabled",
        "aria-modal",
        "aria-multiline",
        "aria-multiselectable",
        "aria-readonly",
        "aria-required",
    }
)
# true/false/undefined attributes.
BOOLEAN_UNDEFINED_ATTRS = frozenset({"aria-expanded", "aria-grabbed", "aria-hidden", "aria-selected"})
# Deprecated in ARIA 1.2 but still defined.
DEPRECATED_ATTRS = frozenset({"aria-dropeffect", "aria-grabbed"})
TRISTATE_ATTRS = frozenset({"aria-checked", "aria-pressed"})
IDREF_ATTRS = frozenset({"aria-activedescendant", "aria-errormessage", "aria-details"})
IDLIST_ATTRS = frozenset({"aria-controls", "aria-describedby", "aria-flowto", "aria-labelledby", "aria-owns"})
INTEGER_ATTRS = frozenset(
    {
        "aria-colcount",
        "aria-colindex",
        "aria-colspan",
        "aria-level",
        "aria-posinset",
        "aria-rowcount",
        "aria-rowindex",
        "aria-rowspan",
        "aria-setsize",
    }
)
# Counts that may be -1 when the total is unknown (ARIA 1.2); every other negative whole number is invalid.
UNKNOWN_SIZE_ATTRS = frozenset({"aria-colcount", "aria-rowcount", "aria-setsize"})
NUMBER_ATTRS = frozenset({"aria-valuemax", "aria-valuemin", "aria-valuenow"})
STRING_ATTRS = frozenset(
    {"aria-keyshortcuts", "aria-label", "aria-placeholder", "aria-roledescription", "aria-valuetext"}
)

KNOWN_ATTRS = (
    BOOLEAN_ATTRS
    | BOOLEAN_UNDEFINED_ATTRS
    | TRISTATE_ATTRS
    | IDREF_ATTRS
    | IDLIST_ATTRS
    | INTEGER_ATTRS
    | NUMBER_ATTRS
    | STRING_ATTRS
    | frozenset(TOKENS)
    | frozenset(TOKEN_LISTS)
)

# A role's required states and properties, as declared in ARIA 1.2 (menuitemradio inherits aria-checked from radio).
# An element is exempt when it is a native element that already supplies the value. `separator` needs aria-valuenow
# only when it is focusable; check.py applies that condition.
REQUIRED_STATES: dict[str, frozenset[str]] = {
    "checkbox": frozenset({"aria-checked"}),
    "combobox": frozenset({"aria-controls", "aria-expanded"}),
    "heading": frozenset({"aria-level"}),
    "menuitemcheckbox": frozenset({"aria-checked"}),
    "menuitemradio": frozenset({"aria-checked"}),
    "meter": frozenset({"aria-valuenow"}),
    "option": frozenset({"aria-selected"}),
    "radio": frozenset({"aria-checked"}),
    "scrollbar": frozenset({"aria-controls", "aria-valuenow"}),
    "separator": frozenset({"aria-valuenow"}),
    "slider": frozenset({"aria-valuenow"}),
    "switch": frozenset({"aria-checked"}),
}
# role -> (tag, attribute, value) pairs; an attribute of None means the tag alone is enough.
# A native checkbox or radio supplies its checked state whichever of these roles it is given, and a range input
# supplies its value.
NATIVE_EXEMPT: dict[str, tuple[tuple[str, str | None, str | None], ...]] = {
    "checkbox": (("input", "type", "checkbox"),),
    "menuitemcheckbox": (("input", "type", "checkbox"),),
    "switch": (("input", "type", "checkbox"),),
    "radio": (("input", "type", "radio"),),
    "menuitemradio": (("input", "type", "radio"),),
    "slider": (("input", "type", "range"),),
    "heading": tuple((f"h{n}", None, None) for n in range(1, 7)),
    "option": (("option", None, None),),
    "meter": (("meter", None, None),),
}
FOCUSABLE_ONLY = frozenset({"separator"})
