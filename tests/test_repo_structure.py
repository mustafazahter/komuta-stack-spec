"""stack-spec reposunun kendi yapisi: belge ozetleri, beceriler, sir tarama."""
import re
from pathlib import Path

import pytest

from conftest import ROOT, codes, run

DOCS = sorted((ROOT / "docs").glob("*.md"))
SKILLS = ["convert-project-to-stack", "write-komuta-yaml", "release-checklist", "new-stack-from-template"]
EXPECTED_DOCS = {
    "STACK-NEDIR", "ANATOMI", "KOMUTA-YAML", "GUVENLIK", "README-STANDARDI", "KOPRU-SOZLESMESI",
    "PROJENI-UYARLA", "PANEL-ISTEGE-BAGLI", "MCP-ILE-KURULUM", "YAYIN-KONTROL-LISTESI", "TOPLULUK-VIDEO", "KATKI", "SSS",
}


def test_all_docs_present():
    assert {p.stem for p in DOCS} == EXPECTED_DOCS


@pytest.mark.parametrize("path", DOCS, ids=lambda p: p.name)
def test_doc_has_three_line_english_summary(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith("# ")
    assert lines[1] == ""
    block = lines[2:5]
    assert all(l.startswith("> ") for l in block), block
    assert block[0].startswith("> EN:")
    assert lines[5] == "" or not lines[5].startswith("> ")


@pytest.mark.parametrize("name", SKILLS)
def test_skill_frontmatter(name):
    text = (ROOT / ".claude" / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text)
    assert m and m.group(1) == name


def test_root_agent_files():
    for fn in ("CLAUDE.md", "AGENTS.md", "LICENSE", "CONTRIBUTING.md", ".gitignore"):
        assert (ROOT / fn).is_file(), fn


def test_template_has_skills_placeholder_and_agent_files():
    t = ROOT / "template"
    assert (t / ".claude" / "skills" / "README.md").is_file()
    assert (t / "CLAUDE.md").is_file() and (t / "AGENTS.md").is_file()


def test_repo_itself_has_no_secret_leaks():
    rep = run(ROOT)
    leaks = [f.render() for f in rep.items if f.code in {"SECRET_LEAK", "CHAT_ID_VALUE", "EMAIL_FOUND"}]
    assert leaks == []
