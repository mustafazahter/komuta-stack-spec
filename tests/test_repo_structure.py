"""stack-spec reposunun kendi yapisi: belge ozetleri, beceriler, sir tarama."""
import re
from pathlib import Path

import pytest

from conftest import ROOT, codes, run

DOCS = sorted((ROOT / "docs").glob("*.md"))
DOCS_TR = sorted((ROOT / "docs" / "tr").glob("*.md"))
SKILLS = ["convert-project-to-stack", "write-komuta-yaml", "release-checklist", "new-stack-from-template"]
EXPECTED_DOCS = {
    "WHAT-IS-A-STACK", "ANATOMY", "KOMUTA-YAML", "SECURITY", "README-STANDARD", "BRIDGE-CONTRACT",
    "ADAPT-YOUR-PROJECT", "OPTIONAL-PANEL", "SETUP-WITH-MCP", "RELEASE-CHECKLIST", "COMMUNITY-VIDEO", "CONTRIBUTING", "FAQ",
}


def test_all_docs_present_in_english_and_turkish():
    assert {p.stem for p in DOCS} == EXPECTED_DOCS
    assert {p.stem for p in DOCS_TR} == EXPECTED_DOCS


@pytest.mark.parametrize("path", DOCS, ids=lambda p: p.name)
def test_english_doc_switch_line(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == f"English · [Türkçe](tr/{path.name})"
    assert lines[1] == "" and lines[2].startswith("# ")
    assert not any(l.startswith("> EN:") for l in lines[:8])


@pytest.mark.parametrize("path", DOCS_TR, ids=lambda p: p.name)
def test_turkish_doc_switch_line(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == f"[English](../{path.name}) · Türkçe"
    assert lines[1] == "" and lines[2].startswith("# ")


LINK_RE = re.compile(r"\]\((?!https?:|#|mailto:)([^)#\s]+)(?:#[^)]*)?\)")


@pytest.mark.parametrize("path", DOCS + DOCS_TR + [ROOT / "README.md", ROOT / "README.tr.md", ROOT / "CONTRIBUTING.md"], ids=lambda p: str(p.relative_to(ROOT)))
def test_relative_links_resolve(path):
    # komuta-stack monorepo belgesi (KOMUTA-EKIBINE-NOTLAR.md) bu repo disinda olabilir.
    missing = []
    text = re.sub(r"`[^`\n]*`", "", path.read_text(encoding="utf-8"))  # satir ici kod ornekleri baglanti degildir
    for m in LINK_RE.finditer(text):
        target = m.group(1)
        if "KOMUTA-EKIBINE-NOTLAR" in target:
            continue
        if not (path.parent / target).exists():
            missing.append(target)
    assert missing == []


def test_kit_is_documented_as_optional():
    """Yeni kural: kit isteğe bağlı; iki belgede (EN+TR) 'Is the kit required? No.' bölümü olmalı."""
    for path, heading in (
        (ROOT / "docs" / "WHAT-IS-A-STACK.md", "## Is the kit required? No."),
        (ROOT / "docs" / "ANATOMY.md", "## Is the kit required? No."),
        (ROOT / "docs" / "tr" / "WHAT-IS-A-STACK.md", "## Kit şart mı? Hayır."),
        (ROOT / "docs" / "tr" / "ANATOMY.md", "## Kit şart mı? Hayır."),
    ):
        text = path.read_text(encoding="utf-8")
        assert heading in text, path
        assert "BRIDGE-CONTRACT.md" in text, path


def test_agent_files_are_english_only():
    """Ajan dosyaları (CLAUDE.md, AGENTS.md, SKILL.md) yalnız İngilizce: Türkçe harf içermez."""
    files = [ROOT / "CLAUDE.md", ROOT / "AGENTS.md", ROOT / "template" / "CLAUDE.md", ROOT / "template" / "AGENTS.md"]
    files += list((ROOT / ".claude" / "skills").glob("*/SKILL.md")) + list((ROOT / "template" / ".claude" / "skills").glob("*/SKILL.md"))
    tr_chars = re.compile("[çğıöşüÇĞİÖŞÜ]")
    bad = [str(f.relative_to(ROOT)) for f in files if tr_chars.search(f.read_text(encoding="utf-8"))]
    assert bad == []


def test_no_old_turkish_doc_names_left():
    old = ["ANATOMI.md", "GUVENLIK.md", "KATKI.md", "KOPRU-SOZLESMESI.md", "MCP-ILE-KURULUM.md", "PANEL-ISTEGE-BAGLI.md",
           "PROJENI-UYARLA.md", "README-STANDARDI.md", "STACK-NEDIR.md", "TOPLULUK-VIDEO.md", "YAYIN-KONTROL-LISTESI.md",
           "SSS.md", "KURULUM.md", "GELISTIRICI.md"]
    hits = []
    for f in list(ROOT.rglob("*.md")) + list(ROOT.rglob("*.yaml")):
        if any(part in {".git", ".venv", ".pytest_cache"} for part in f.relative_to(ROOT).parts):
            continue
        text = f.read_text(encoding="utf-8")
        hits += [(str(f.relative_to(ROOT)), o) for o in old if o in text]
    assert hits == []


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


def test_template_readmes_and_docs_layout():
    t = ROOT / "template"
    assert (t / "README.md").is_file() and (t / "README.tr.md").is_file()
    assert not (t / "README.en.md").exists() and not (ROOT / "README.en.md").exists()
    for name in ("SETUP.md", "DEVELOPER.md"):
        assert (t / "docs" / name).is_file() and (t / "docs" / "tr" / name).is_file()
    assert "optional" in (t / "README.md").read_text(encoding="utf-8").lower()


def test_repo_itself_has_no_secret_leaks():
    rep = run(ROOT)
    leaks = [f.render() for f in rep.items if f.code in {"SECRET_LEAK", "CHAT_ID_VALUE", "EMAIL_FOUND"}]
    assert leaks == []
