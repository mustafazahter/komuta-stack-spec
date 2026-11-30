"""The Komuta console asks for whatever a pasted komuta.yaml leaves open before it plans. The validator mirrors those
rules (`--console`) and warns about shapes the console would misread."""
import json
import subprocess
import sys

import pytest
import yaml

import validate_stack as vs
from conftest import ROOT, codes, run

BASE = """\
name: <stack-adi>
target:
  project: <proje-adi>
  region: Germany-East
  connections:
    git: <git-baglanti-adi>
    registry: komuta
services:
  - name: api
    source:
      repository: https://github.com/<kullanici>/<repo>.git
      strategy: dockerfile
    build:
      strategy: dockerfile
  - name: worker
    source:
      repository: https://github.com/<kullanici>/<repo>.git
      strategy: dockerfile
"""


def choices(text):
    return vs.console_choices(text, yaml.safe_load(text))


def kinds(text):
    return [(c["kind"], c["token"]) for c in choices(text)]


def test_placeholders_become_pickers_and_services_share_one_repository():
    got = choices(BASE)
    assert [c["kind"] for c in got] == ["project", "git", "repository", "text"]
    repo = next(c for c in got if c["kind"] == "repository")
    assert repo["token"] == "https://github.com/<kullanici>/<repo>.git" and repo["name"] == "api, worker"
    assert ("text", "<stack-adi>") in kinds(BASE)
    assert all(c["token"] not in ("<kullanici>", "<repo>") for c in got)      # asked as one repository, not twice


def test_omitted_target_values_are_asked_and_connections_only_for_source_builds():
    shared = "name: demo\nservices:\n  - name: api\n    source: {repository: https://github.com/a/b.git}\n"
    assert kinds(shared) == [("project", "target.project"), ("git", "target.connections.git"),
                             ("registry", "target.connections.registry")]
    image_only = ("name: demo\nservices:\n  - name: api\n    build: {strategy: image}\n    image: {name: nginx}\n")
    assert kinds(image_only) == [("project", "target.project")]
    filled = "name: demo\ntarget: {project: p, connections: {git: g, registry: r}}\nservices:\n  - name: a\n"
    assert kinds(filled) == []
    empty_project = "name: demo\ntarget:\n  project: ''\n  connections: {git: g, registry: r}\nservices: []\n"
    assert kinds(empty_project) == [("project", "target.project")]


def test_comment_lines_are_not_asked_but_a_value_line_comment_is_flagged():
    text = BASE + "# value: <only-in-a-comment>\n"
    assert all(c["token"] != "<only-in-a-comment>" for c in choices(text))
    trailing = BASE.replace("region: Germany-East", "region: Germany-East   # ornek (/hook/<ad>)")
    assert ("text", "<ad>") in kinds(trailing)                                  # the console really asks this one
    rep = vs.Report()
    vs.check_console_flow(trailing, yaml.safe_load(trailing), "komuta.yaml", rep)
    assert "CONSOLE_COMMENT_PLACEHOLDER" in codes(rep, "WARNING")
    clean = vs.Report()
    vs.check_console_flow(BASE, yaml.safe_load(BASE), "komuta.yaml", clean)
    assert "CONSOLE_COMMENT_PLACEHOLDER" not in codes(clean)


def test_block_scalar_lines_are_text_not_keys():
    text = ("name: demo\ntarget: {project: p, connections: {git: g, registry: r}}\nservices:\n"
            "  - name: api\n    notes: |\n      repository: <not-a-repo>\n    source: {repository: https://github.com/a/b.git}\n")
    got = choices(text)
    assert [(c["kind"], c["token"]) for c in got] == [("text", "<not-a-repo>")]


def test_shapes_the_console_does_not_recognise_are_flagged():
    for bad in ("<proje-adı>", "<ad/soyad>", "<1>"):
        text = BASE.replace("<proje-adi>", bad)
        rep = vs.Report()
        vs.check_console_flow(text, yaml.safe_load(text), "komuta.yaml", rep)
        assert "CONSOLE_PLACEHOLDER_SHAPE" in codes(rep, "WARNING"), bad
        assert bad not in [c["token"] for c in choices(text)]


def test_template_and_examples_make_no_console_warnings():
    paths = [ROOT / "template" / "komuta.yaml", *sorted((ROOT / "examples").glob("*.yaml"))]
    for p in paths:
        rep = run(p, allow_placeholders=True)
        bad = {c for c in codes(rep) if c.startswith("CONSOLE_")}
        assert not bad, (p.name, bad)


def test_cli_console_flag_lists_the_questions_and_json_carries_them(tmp_path):
    f = tmp_path / "komuta.yaml"
    f.write_text(BASE, encoding="utf-8")
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "validate_stack.py"), str(f), "--allow-placeholders",
                          "--console", "--no-secret-scan"], capture_output=True, text=True)
    assert "proje secici: <proje-adi>" in out.stdout and "repo secici" in out.stdout
    js = subprocess.run([sys.executable, str(ROOT / "tools" / "validate_stack.py"), str(f), "--allow-placeholders",
                         "--console", "--no-secret-scan", "--format", "json"], capture_output=True, text=True)
    assert [c["kind"] for c in json.loads(js.stdout)["console_choices"]] == ["project", "git", "repository", "text"]
