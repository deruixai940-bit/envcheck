from envcheck import compare, main, parse_env


def test_parse_basic_and_comments():
    env = parse_env("# comment\nDATABASE_URL=postgres://x\n\nPORT=8080\n")
    assert env.values == {"DATABASE_URL": "postgres://x", "PORT": "8080"}


def test_parse_export_quotes_and_inline_comment():
    env = parse_env('export API_KEY="sk-123" \nNAME=\'my app\'\nDEBUG=1 # on\n')
    assert env.values["API_KEY"] == "sk-123"
    assert env.values["NAME"] == "my app"
    assert env.values["DEBUG"] == "1"


def test_parse_tracks_duplicates():
    env = parse_env("A=1\nA=2\n")
    assert env.values["A"] == "2"
    assert env.duplicates == ["A"]


def test_compare_missing_empty_extra():
    env = parse_env("A=1\nB=\nEXTRA=9\n")
    example = parse_env("A=\nB=default\nC=required\n")
    report = compare(env, example)
    assert report.missing == ["C"]
    assert report.empty == ["B"]
    assert report.extra == ["EXTRA"]


def test_main_exit_codes(tmp_path):
    env = tmp_path / ".env"
    example = tmp_path / ".env.example"
    example.write_text("A=1\nB=2\n")
    env.write_text("A=1\n")
    args = ["--env", str(env), "--example", str(example)]
    assert main(args) == 1  # B missing
    env.write_text("A=1\nB=2\n")
    assert main(args) == 0
    assert main(["--env", str(tmp_path / "nope"),
                 "--example", str(example)]) == 2


def test_strict_fails_on_extra(tmp_path):
    env = tmp_path / ".env"
    example = tmp_path / ".env.example"
    example.write_text("A=1\n")
    env.write_text("A=1\nSURPRISE=2\n")
    args = ["--env", str(env), "--example", str(example)]
    assert main(args) == 0
    assert main(args + ["--strict"]) == 1
