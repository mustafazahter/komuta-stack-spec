import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from stack_kit import BridgeConfig, Stack, create_app  # noqa: E402

TOKEN = "test-token-0123456789abcdef"
AUTH = {"Authorization": f"Bearer {TOKEN}"}


def make_client() -> TestClient:
    stack = Stack("demo", "0.0.1")
    app = create_app(stack, config=BridgeConfig(token=TOKEN), plugins_dir=str(ROOT / "plugins"))
    return TestClient(app)


def test_plugin_loaded_and_manifest_protected():
    with make_client() as c:
        assert c.get("/health").json()["ok"] is True
        assert c.get("/bridge/manifest").status_code == 401
        manifest = c.get("/bridge/manifest", headers=AUTH).json()
        names = {t["name"] for t in manifest["tools"]}
        assert {"ornek.selam", "ornek.gonder"} <= names
        assert manifest["plugin_errors"] == []


def test_side_effect_tool_needs_confirmation():
    with make_client() as c:
        r = c.post("/bridge/call/ornek.gonder", headers=AUTH, json={"args": {"hedef": "x"}}).json()
        assert r["needs_confirmation"] is True
        r2 = c.post("/bridge/call/ornek.gonder", headers=AUTH,
                    json={"args": {"hedef": "x"}, "confirm_id": r["confirm_id"]}).json()
        assert r2["ok"] is True and r2["result"]["durum"] == "tamam"


def test_read_tool_runs():
    with make_client() as c:
        r = c.post("/bridge/call/ornek.selam", headers=AUTH, json={"args": {"isim": "Ada"}}).json()
        assert r == {"ok": True, "result": {"mesaj": "merhaba Ada"}}


def test_incoming_hook_requires_auth():
    with make_client() as c:
        assert c.post("/hook/ornek", json={"a": 1}).status_code == 401
        r = c.post("/hook/ornek", headers=AUTH, json={"a": 1}).json()
        assert r == {"ok": True, "result": {"alindi": {"a": 1}}}
