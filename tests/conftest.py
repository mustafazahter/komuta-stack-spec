import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import validate_stack as vs  # noqa: E402


@pytest.fixture
def good_stack(tmp_path):
    """template/ kopyasi, yer tutucular doldurulmus: temiz geçmesi gereken stack."""
    dst = tmp_path / "stack"
    shutil.copytree(ROOT / "template", dst)
    for f in dst.rglob("*"):
        if not f.is_file() or f.suffix in {".pyc"}:
            continue
        text = f.read_text(encoding="utf-8")
        if f.name in {"komuta.yaml", ".env.example"}:
            text = re.sub(r"<[A-Za-z0-9ÇĞİÖŞÜçğıöşü_.\- /]+>", "abc-stack", text)
            text = text.replace("https://github.com/abc-stack/abc-stack.git", "https://github.com/acme/demo.git")
        else:
            text = re.sub(r"<[A-ZÇĞİÖŞÜ][A-ZÇĞİÖŞÜ0-9 _-]+>", "DEMO", text)
        f.write_text(text, encoding="utf-8")
    return dst


def codes(report, severity=None):
    return {f.code for f in report.items if severity is None or f.severity == severity}


def run(path, **kw):
    return vs.run(path, **kw)


def edit(path: Path, old: str, new: str):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{old!r} {path.name} içinde yok"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def edit_re(path: Path, pattern: str, new: str):
    text = path.read_text(encoding="utf-8")
    out, n = re.subn(pattern, new, text, count=1, flags=re.MULTILINE)
    assert n == 1, f"{pattern!r} {path.name} içinde yok"
    path.write_text(out, encoding="utf-8")
