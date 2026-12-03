from aria_attribute_validator.cli import main


def test_the_seeded_page_matches_the_committed_report(examples, monkeypatch, capsys):
    monkeypatch.chdir(examples.parent)  # the report prints the path as given, so run from the project folder
    assert main(["examples/page.html"]) == 1
    assert capsys.readouterr().out == (examples / "expected-report.txt").read_text(encoding="utf-8")


def test_a_clean_file_exits_zero(tmp_path, capsys):
    page = tmp_path / "ok.html"
    page.write_text('<button aria-pressed="false">x</button>', encoding="utf-8")
    assert main([str(page)]) == 0
    assert capsys.readouterr().out == "0 problems\n"


def test_an_unreadable_file_exits_two(tmp_path, capsys):
    assert main([str(tmp_path / "missing.html")]) == 2
    assert "cannot read" in capsys.readouterr().err


def test_an_unreadable_file_does_not_stop_the_other_files(tmp_path, capsys):
    bad = tmp_path / "bad.html"
    bad.write_bytes(b"\xff\xfe<div>")
    first = tmp_path / "first.html"
    first.write_text('<div role="buton">x</div>', encoding="utf-8")
    last = tmp_path / "last.html"
    last.write_text('<div aria-colour="red">x</div>', encoding="utf-8")
    assert main([str(first), str(tmp_path / "missing.html"), str(bad), str(last)]) == 2
    out, err = capsys.readouterr()
    assert out.splitlines() == [
        f'{first}:1: unknown-role: role "buton" is not a WAI-ARIA 1.2 role',
        f'{last}:1: unknown-attribute: "aria-colour" is not a WAI-ARIA 1.2 attribute',
        "2 problems",
    ]
    assert err.count("cannot read") == 2


def test_an_unreadable_file_exits_two_even_with_no_problems(tmp_path, capsys):
    ok = tmp_path / "ok.html"
    ok.write_text("<p>x</p>", encoding="utf-8")
    assert main([str(tmp_path / "missing.html"), str(ok)]) == 2
    assert capsys.readouterr().out == "0 problems\n"
