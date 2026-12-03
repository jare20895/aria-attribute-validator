from aria_attribute_validator.check import check


def rules(html):
    return [p.rule for p in check(html)]


def test_a_clean_page_has_no_problems():
    assert rules('<button aria-pressed="true" aria-label="Mute">M</button>') == []


def test_roles_must_be_known_and_concrete():
    assert rules('<div role="buton">x</div>') == ["unknown-role"]
    assert rules('<div role="widget">x</div>') == ["abstract-role"]
    assert rules('<div role="">x</div>') == ["empty-role"]


def test_only_the_first_role_token_is_checked():
    assert rules('<div role="button checkbox" aria-checked="true">x</div>') == []


def test_unknown_aria_attributes_are_reported():
    assert rules('<div aria-colour="red">x</div>') == ["unknown-attribute"]


def test_boolean_and_tristate_values():
    assert rules('<div aria-hidden="yes">x</div>') == ["invalid-value"]
    assert rules('<div aria-hidden="TRUE">x</div>') == []
    assert rules('<button aria-pressed="mixed">x</button>') == []
    assert rules('<button aria-pressed="on">x</button>') == ["invalid-value"]


def test_integers_and_numbers():
    assert rules('<h2 aria-level="0">x</h2>') == ["invalid-value"]
    assert rules('<h2 aria-level="2">x</h2>') == []
    assert rules('<div role="slider" aria-valuenow="-2.5" aria-label="v">x</div>') == []
    assert rules('<div role="slider" aria-valuenow="forty" aria-label="v">x</div>') == ["invalid-value"]


def test_token_values_are_checked():
    assert rules('<div aria-live="sometimes">x</div>') == ["invalid-value"]
    assert rules('<div aria-live="polite">x</div>') == []


def test_id_references_must_exist():
    assert rules('<span aria-labelledby="a b">x</span><i id="a"></i>') == ["missing-id"]
    assert rules('<span aria-labelledby="a">x</span><i id="a"></i>') == []
    assert rules('<span aria-controls="nowhere">x</span>') == ["missing-id"]


def test_checkbox_needs_checked_unless_it_is_a_native_checkbox():
    assert rules('<div role="checkbox" tabindex="0">x</div>') == ["missing-required-state"]
    assert rules('<div role="checkbox" aria-checked="false">x</div>') == []
    assert rules('<input type="checkbox">') == []
    # The native checkbox supplies the state, so no aria-checked is required. Redundant roles are not flagged.
    assert rules('<input type="checkbox" role="checkbox">') == []


def test_a_native_checkbox_still_has_its_value_checked():
    assert rules('<input type="checkbox" aria-checked="yes">') == ["invalid-value"]


def test_problems_are_sorted_by_line():
    html = '<p>\n<div role="buton">x</div>\n<div aria-colour="a">y</div>\n</p>'
    assert [(p.line, p.rule) for p in check(html)] == [(2, "unknown-role"), (3, "unknown-attribute")]


# Fixes from the 2026-11-24 comparison with the W3C ARIA 1.2 document


def test_banner_is_a_role():
    assert rules('<header role="banner">x</header>') == []


def test_true_false_attributes_do_not_take_undefined_but_true_false_undefined_ones_do():
    assert rules('<input aria-required="undefined">') == ["invalid-value"]
    assert rules('<div aria-hidden="undefined">x</div>') == []
    assert rules('<button aria-expanded="undefined">x</button>') == []
    assert rules('<div role="option" aria-selected="undefined">x</div>') == []


def test_aria_invalid_and_orientation_tokens():
    assert rules('<input aria-invalid="spelling">') == []
    assert rules('<input aria-invalid="yes">') == ["invalid-value"]
    assert rules('<div role="toolbar" aria-orientation="undefined">x</div>') == []


def test_token_lists_accept_several_tokens():
    assert rules('<div aria-live="polite" aria-relevant="additions text">x</div>') == []
    assert rules('<div aria-relevant="additions sometimes">x</div>') == ["invalid-value"]
    assert rules('<div aria-relevant="  ">x</div>') == ["invalid-value"]


def test_deprecated_attributes_are_reported():
    assert rules('<div aria-grabbed="false">x</div>') == ["deprecated-attribute"]
    assert rules('<div aria-dropeffect="copy move">x</div>') == ["deprecated-attribute"]


def test_more_roles_have_required_states():
    assert rules('<div role="heading">x</div>') == ["missing-required-state"]
    assert rules('<div role="heading" aria-level="2">x</div>') == []
    assert rules('<h2 role="heading">x</h2>') == []
    assert rules('<input role="combobox" aria-expanded="false">') == ["missing-required-state"]
    assert rules('<input role="combobox" aria-expanded="false" aria-controls="l"><ul id="l"></ul>') == []
    assert rules('<div role="option">x</div>') == ["missing-required-state"]
    assert rules('<option role="option">x</option>') == []
    assert rules('<div role="meter">x</div>') == ["missing-required-state"]
    assert rules('<div role="scrollbar" aria-valuenow="3">x</div>') == ["missing-required-state"]


def test_separator_needs_a_value_only_when_focusable():
    assert rules('<div role="separator"></div>') == []
    assert rules('<div role="separator" tabindex="-1"></div>') == []
    assert rules('<div role="separator" tabindex="0"></div>') == ["missing-required-state"]
    assert rules('<div role="separator" tabindex="0" aria-valuenow="50"></div>') == []


# Fixes from the pre-release review


def test_unknown_size_counts_accept_minus_one_only():
    assert rules('<li aria-setsize="-1" aria-posinset="1">x</li>') == []
    assert rules('<div role="grid" aria-rowcount="-1" aria-colcount="-1">x</div>') == []
    assert rules('<li aria-setsize="-2" aria-posinset="1">x</li>') == ["invalid-value"]
    assert rules('<li aria-setsize="3" aria-posinset="-1">x</li>') == ["invalid-value"]
    assert rules('<h2 aria-level="-1">x</h2>') == ["invalid-value"]


def test_numbers_follow_the_html_floating_point_grammar():
    for value in ("-2.5", ".5", "1e2", "1.5E-3", "-.25"):
        assert rules(f'<div role="slider" aria-valuenow="{value}">x</div>') == [], value
    for value in ("+1", "1.", "1e", "e2", "", "٣"):
        assert rules(f'<div role="slider" aria-valuenow="{value}">x</div>') == ["invalid-value"], value


def test_whole_numbers_take_ascii_digits_only():
    assert rules('<h2 aria-level="٣">x</h2>') == ["invalid-value"]
    assert rules('<li aria-setsize="٣" aria-posinset="1">x</li>') == ["invalid-value"]


def test_every_missing_id_in_a_list_is_reported():
    problems = check('<p aria-describedby="m1 m2 m1 here">x</p><i id="here"></i>')
    assert [p.message for p in problems] == [
        'aria-describedby refers to id "m1", which is not in this page',
        'aria-describedby refers to id "m2", which is not in this page',
    ]


def test_native_checkbox_radio_and_range_supply_state_for_their_other_roles():
    assert rules('<input type="checkbox" role="switch">') == []
    assert rules('<input type="checkbox" role="menuitemcheckbox">') == []
    assert rules('<input type="radio" role="menuitemradio">') == []
    assert rules('<input type="range" role="slider">') == []
    assert rules('<div role="switch">x</div>') == ["missing-required-state"]
    assert rules('<input type="radio" role="switch">') == ["missing-required-state"]


def test_a_repeated_attribute_uses_the_first_value_like_a_browser():
    assert rules('<div aria-hidden="true" aria-hidden="yes">x</div>') == []
    assert rules('<div aria-hidden="yes" aria-hidden="true">x</div>') == ["invalid-value"]
