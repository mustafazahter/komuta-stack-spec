"""validate_stack.py testleri: gecen ve kalan ornekler."""
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import ROOT, codes, edit, edit_re, run

VALIDATOR = ROOT / "tools" / "validate_stack.py"
EXAMPLES = sorted((ROOT / "examples").glob("*.yaml"))


# ---------------------------------------------------------------- gecenler

def test_examples_exist():
    assert len(EXAMPLES) == 5


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.name)
def test_examples_pass(path):
    rep = run(path, allow_placeholders=True)
    assert rep.count("ERROR") == 0, [f.render() for f in rep.items if f.severity == "ERROR"]
    assert rep.count("WARNING") == 0, [f.render() for f in rep.items if f.severity == "WARNING"]


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.name)
def test_examples_fail_without_placeholder_mode(path):
    assert "PLACEHOLDER" in codes(run(path), "ERROR")


def test_template_passes_in_template_mode():
    rep = run(ROOT / "template", allow_placeholders=True)
    assert rep.count("ERROR") == 0, [f.render() for f in rep.items if f.severity == "ERROR"]
    assert rep.count("WARNING") == 0


def test_template_fails_strict_placeholder():
    rep = run(ROOT / "template")
    assert "PLACEHOLDER" in codes(rep, "ERROR")


def test_filled_template_is_clean(good_stack):
    rep = run(good_stack)
    assert rep.count("ERROR") == 0, [f.render() for f in rep.items if f.severity == "ERROR"]
    assert rep.count("WARNING") == 0, [f.render() for f in rep.items if f.severity == "WARNING"]


# ---------------------------------------------------------------- yapi / dosyalar

def test_missing_required_files(good_stack):
    (good_stack / "README.tr.md").unlink()
    (good_stack / "LICENSE").unlink()
    c = codes(run(good_stack), "ERROR")
    assert "FILE_MISSING" in c


def test_readme_tr_is_required_in_new_layout(good_stack):
    (good_stack / "README.tr.md").unlink()
    rep = run(good_stack)
    assert any(f.code == "FILE_MISSING" and f.file == "README.tr.md" for f in rep.items if f.severity == "ERROR")


def _make_legacy(stack):
    """Eski düzen: README.md = TR, README.en.md = EN, README.tr.md yok."""
    en = (stack / "README.md").read_text(encoding="utf-8").replace("README.tr.md", "README.md")
    tr = (stack / "README.tr.md").read_text(encoding="utf-8").replace('href="README.md"', 'href="README.en.md"').replace("](README.md)", "](README.en.md)")
    (stack / "README.en.md").write_text(en, encoding="utf-8")
    (stack / "README.md").write_text(tr, encoding="utf-8")
    (stack / "README.tr.md").unlink()


def test_legacy_layout_is_a_warning_with_migration_help(good_stack):
    _make_legacy(good_stack)
    rep = run(good_stack)
    assert rep.count("ERROR") == 0, [f.render() for f in rep.items if f.severity == "ERROR"]
    legacy = [f for f in rep.items if f.code == "README_LEGACY_LAYOUT"]
    assert len(legacy) == 1 and legacy[0].severity == "WARNING"
    assert "git mv README.md README.tr.md" in legacy[0].message and "git mv README.en.md README.md" in legacy[0].message
    # diger kontroller calismaya devam eder: eski README.md Turkce konulari aranir, bozulursa uyari
    assert "README_SECTION" not in codes(rep)


def test_legacy_layout_other_checks_still_run(good_stack):
    _make_legacy(good_stack)
    edit(good_stack / "komuta.yaml", "createMissingProject: false", "createMissingProject: true")
    assert "CREATE_MISSING_PROJECT" in codes(run(good_stack), "ERROR")


def test_legacy_layout_fails_only_in_strict_cli(good_stack):
    _make_legacy(good_stack)
    base = [sys.executable, str(VALIDATOR), str(good_stack)]
    assert subprocess.run(base, capture_output=True, text=True).returncode == 0
    assert subprocess.run(base + ["--strict"], capture_output=True, text=True).returncode == 1


def test_partial_migration_warns_about_leftover_readme_en(good_stack):
    (good_stack / "README.en.md").write_text("old\n", encoding="utf-8")
    rep = run(good_stack)
    assert rep.count("ERROR") == 0
    assert "README_LEGACY_FILE" in codes(rep, "WARNING")
    assert "README_LEGACY_LAYOUT" not in codes(rep)


def test_half_migrated_readme_is_an_error_not_legacy(good_stack):
    """README.md is already English, README.en.md left over, README.tr.md never created."""
    (good_stack / "README.en.md").write_text("old\n", encoding="utf-8")
    (good_stack / "README.tr.md").unlink()
    rep = run(good_stack)
    assert any(f.code == "FILE_MISSING" and f.file == "README.tr.md" for f in rep.items if f.severity == "ERROR")
    assert "README_LEGACY_LAYOUT" not in codes(rep)
    assert "README_LEGACY_FILE" in codes(rep, "WARNING")


def test_readmes_must_link_to_each_other(good_stack):
    text = (good_stack / "README.md").read_text(encoding="utf-8").replace("README.tr.md", "OTHER.md")
    (good_stack / "README.md").write_text(text, encoding="utf-8")
    rep = run(good_stack)
    assert any(f.code == "README_LANG_SWITCH" and f.file == "README.md" for f in rep.items)
    assert not any(f.code == "README_LANG_SWITCH" and f.file == "README.tr.md" for f in rep.items)


def test_english_readme_topics_checked(good_stack):
    (good_stack / "README.md").write_text("# Demo\n\n" + "text " * 80 + "\n[Türkçe](README.tr.md)\n", encoding="utf-8")
    sections = [f for f in run(good_stack).items if f.code == "README_SECTION" and f.file == "README.md"]
    assert len(sections) == 2  # install, security


def test_stack_without_kit_is_valid(good_stack):
    """Kit isteğe bağlı: komuta.yaml + Dockerfile + READMEs + LICENSE + .env.example yeter; doğrulayıcı kit'e bakmaz."""
    import shutil

    for name in ("stack_kit", "plugins", "src", "tests", "scripts"):
        shutil.rmtree(good_stack / name)
    for name in ("docker-compose.yml", "requirements.txt"):
        (good_stack / name).unlink()
    rep = run(good_stack)
    assert rep.count("ERROR") == 0, [f.render() for f in rep.items if f.severity == "ERROR"]
    # plugins/ kit'e ait: artik onerilen dosya degil
    assert not any(f.code == "FILE_RECOMMENDED" and f.file == "plugins" for f in rep.items)


def test_minimal_stack_only_required_files(tmp_path):
    shutil_ = __import__("shutil")
    src = ROOT / "template"
    dst = tmp_path / "min"
    dst.mkdir()
    for name in ("komuta.yaml", "Dockerfile", ".env.example", "LICENSE", "README.md", "README.tr.md"):
        shutil_.copy(src / name, dst / name)
    rep = run(dst, allow_placeholders=True)
    assert rep.count("ERROR") == 0, [f.render() for f in rep.items if f.severity == "ERROR"]


def test_missing_dockerfile(good_stack):
    (good_stack / "Dockerfile").unlink()
    assert "DOCKERFILE_MISSING" in codes(run(good_stack), "ERROR")


def test_dotenv_not_ignored(good_stack):
    (good_stack / ".env").write_text("A=b\n")
    (good_stack / ".gitignore").write_text("__pycache__/\n")
    assert "DOTENV_NOT_IGNORED" in codes(run(good_stack), "ERROR")


def test_dotenv_ignored_is_warning(good_stack):
    (good_stack / ".env").write_text("A=b\n")
    rep = run(good_stack)
    assert "DOTENV_PRESENT" in codes(rep, "WARNING")
    assert "DOTENV_NOT_IGNORED" not in codes(rep)


# ---------------------------------------------------------------- manifest kurallari

def test_yaml_parse_error(good_stack):
    (good_stack / "komuta.yaml").write_text("version: 1\nname: [oops\n")
    assert "YAML_PARSE" in codes(run(good_stack), "ERROR")


def test_duplicate_key(good_stack):
    edit(good_stack / "komuta.yaml", "version: 1\n", "version: 1\nversion: 1\n")
    assert "YAML_PARSE" in codes(run(good_stack), "ERROR")


def test_multi_document_and_anchor(good_stack):
    (good_stack / "komuta.yaml").write_text("version: 1\n---\nversion: 1\n")
    assert "YAML_MULTI_DOC" in codes(run(good_stack), "ERROR")
    (good_stack / "komuta.yaml").write_text("a: &x 1\nb: *x\n")
    assert "YAML_ANCHOR" in codes(run(good_stack), "ERROR")


def test_stack_wrapper_rejected(good_stack):
    (good_stack / "komuta.yaml").write_text("stack:\n  version: 1\n")
    c = codes(run(good_stack), "ERROR")
    assert "UNKNOWN_TOP_KEY" in c and "VERSION" in c


def test_version_must_be_one(good_stack):
    edit(good_stack / "komuta.yaml", "version: 1", "version: 2")
    assert "VERSION" in codes(run(good_stack), "ERROR")


def test_secrets_map_instead_of_list(good_stack):
    p = good_stack / "komuta.yaml"
    text = p.read_text()
    start = text.index("secrets:")
    end = text.index("services:")
    p.write_text(text[:start] + "secrets:\n  bridge-token:\n    source: generate\n\n" + text[end:])
    assert "LIST_NOT_MAP" in codes(run(good_stack), "ERROR")


def test_env_map_instead_of_list(good_stack):
    p = good_stack / "komuta.yaml"
    text = p.read_text()
    start = text.index("    env:\n")
    end = text.index("    storage:\n")
    p.write_text(text[:start] + "    env:\n      LOG_LEVEL: info\n" + text[end:])
    assert "LIST_NOT_MAP" in codes(run(good_stack), "ERROR")


def test_sensitive_name_with_inline_value(good_stack):
    edit(good_stack / "komuta.yaml", "      - name: LOG_LEVEL\n        value: info\n",
         "      - name: LOG_LEVEL\n        value: info\n      - name: STRIPE_API_KEY\n        value: abc\n")
    assert "SECRET_VALUE_NOT_ALLOWED" in codes(run(good_stack), "ERROR")


def test_create_missing_project_true(good_stack):
    edit(good_stack / "komuta.yaml", "createMissingProject: false", "createMissingProject: true")
    assert "CREATE_MISSING_PROJECT" in codes(run(good_stack), "ERROR")


def test_create_missing_project_missing_warns(good_stack):
    edit_re(good_stack / "komuta.yaml", r"^  createMissingProject:.*\n", "")
    assert "CREATE_MISSING_PROJECT_DEFAULT" in codes(run(good_stack), "WARNING")


def test_prebuilt_image_rejected(good_stack):
    edit(good_stack / "komuta.yaml", "strategy: dockerfile", "strategy: image")
    assert "PREBUILT_IMAGE" in codes(run(good_stack), "ERROR")


def test_compute_package_key(good_stack):
    edit_re(good_stack / "komuta.yaml", r"^      plan: dz-dev", "      package: dz-dev")
    c = codes(run(good_stack), "ERROR")
    assert "COMPUTE_PACKAGE" in c and "COMPUTE_PLAN" in c


def test_health_http_needs_path_and_port(good_stack):
    edit(good_stack / "komuta.yaml", "        path: /health\n        port: 8080\n        initialDelaySeconds: 5",
         "        port: 8080\n        initialDelaySeconds: 5")
    assert "HTTP_PROBE_TARGET_REQUIRED" in codes(run(good_stack), "ERROR")


def test_health_type_invalid(good_stack):
    edit(good_stack / "komuta.yaml", "type: httpGet", "type: http")
    assert "PROBE_TYPE_INVALID" in codes(run(good_stack), "ERROR")


def test_exec_probe_needs_command(good_stack):
    edit(good_stack / "komuta.yaml", "type: httpGet", "type: exec")
    assert "EXEC_PROBE_COMMAND_REQUIRED" in codes(run(good_stack), "ERROR")


def test_secret_reference_not_found(good_stack):
    edit(good_stack / "komuta.yaml", "secret: bridge-token", "secret: yok-boyle-sir")
    assert "SECRET_REFERENCE_NOT_FOUND" in codes(run(good_stack), "ERROR")


def test_env_value_conflict(good_stack):
    edit(good_stack / "komuta.yaml", "      - name: BRIDGE_TOKEN\n        sensitive: true\n",
         "      - name: BRIDGE_TOKEN\n        value: x\n        sensitive: true\n")
    assert "ENV_VALUE_CONFLICT" in codes(run(good_stack), "ERROR")


def test_service_ref_requires_public(tmp_path):
    f = tmp_path / "komuta.yaml"
    f.write_text(_two_service_manifest(web_public=False))
    assert "SERVICE_REFERENCE_NOT_PUBLIC" in codes(run(f, secret_scan=False), "ERROR")
    f.write_text(_two_service_manifest(web_public=True))
    assert "SERVICE_REFERENCE_NOT_PUBLIC" not in codes(run(f, secret_scan=False))


def test_cross_stack_service_ref(tmp_path):
    f = tmp_path / "komuta.yaml"
    f.write_text(_two_service_manifest(web_public=False).replace(
        "service:\n            name: web\n", "service:\n            stack: baska-stack\n            name: web\n"))
    assert "SERVICE_REFERENCE_NOT_PUBLIC" not in codes(run(f, secret_scan=False))


def test_addon_password_must_be_sensitive(tmp_path):
    f = tmp_path / "komuta.yaml"
    f.write_text(_addon_manifest(sensitive=False))
    assert "ADDON_PASSWORD_MUST_BE_SENSITIVE" in codes(run(f, secret_scan=False), "ERROR")
    f.write_text(_addon_manifest(sensitive=True))
    assert run(f, secret_scan=False).count("ERROR") == 0


def test_addon_reference_not_found(tmp_path):
    f = tmp_path / "komuta.yaml"
    f.write_text(_addon_manifest(sensitive=True).replace("name: db\n            property", "name: yok-db\n            property"))
    assert "ADDON_REFERENCE_NOT_FOUND" in codes(run(f, secret_scan=False), "ERROR")


def test_storage_cannot_be_shared(tmp_path):
    f = tmp_path / "komuta.yaml"
    f.write_text(_two_service_manifest(web_public=True, shared_disk=True))
    assert "STORAGE_SHARED" in codes(run(f, secret_scan=False), "ERROR")


@pytest.mark.parametrize("field,code", [
    ("    storage:\n      - name: d1\n        mountPath: /d\n        plan: storage-free\n", "STORAGE_WORKLOAD_UNSUPPORTED"),
    ("    health:\n      readiness:\n        type: tcpSocket\n        port: 80\n", "HEALTH_WORKLOAD_UNSUPPORTED"),
    ("    ports:\n      - containerPort: 80\n", "PORTS_WORKLOAD_UNSUPPORTED"),
    ("    rollout:\n      strategy: canary\n", "ROLLOUT_WORKLOAD_UNSUPPORTED"),
    ("    network:\n      public: true\n", "PUBLIC_NETWORK_WORKLOAD_UNSUPPORTED"),
])
def test_batch_workload_forbidden_fields(tmp_path, field, code):
    f = tmp_path / "komuta.yaml"
    f.write_text(_job_manifest("job") + field)
    assert code in codes(run(f, secret_scan=False), "ERROR")


def test_job_replicas_forbidden(tmp_path):
    f = tmp_path / "komuta.yaml"
    f.write_text(_job_manifest("job").replace("      plan: dz-nano\n", "      plan: dz-nano\n      replicas:\n        mode: fixed\n        count: 2\n"))
    assert "REPLICAS_WORKLOAD_UNSUPPORTED" in codes(run(f, secret_scan=False), "ERROR")


def test_cronjob_requires_schedule(tmp_path):
    f = tmp_path / "komuta.yaml"
    f.write_text(_job_manifest("cronjob"))
    assert "SCHEDULE_REQUIRED" in codes(run(f, secret_scan=False), "ERROR")
    f.write_text(_job_manifest("cronjob") + "    schedule:\n      cron: \"0 3 * * *\"\n")
    assert "SCHEDULE_REQUIRED" not in codes(run(f, secret_scan=False))


def test_replicas_autoscale_range(good_stack):
    edit_re(good_stack / "komuta.yaml", r"^(      plan: dz-dev.*)\n",
            r"\1\n      replicas:\n        mode: autoscale\n        min: 3\n        max: 1\n")
    assert "REPLICAS_RANGE_INVALID" in codes(run(good_stack), "ERROR")


def test_platform_guid_rejected(good_stack):
    edit(good_stack / "komuta.yaml", "project: abc-stack", "project: 3a24ba41-2958-e941-1aae-da3f50af1abd")
    assert "PLATFORM_GUID" in codes(run(good_stack), "ERROR")


def test_domain_requires_public_service(tmp_path):
    f = tmp_path / "komuta.yaml"
    f.write_text(_two_service_manifest(web_public=False) + "domains:\n  - hostname: app.example.com\n    service: web\n")
    assert "DOMAIN_REQUIRES_PUBLIC_SERVICE" in codes(run(f, secret_scan=False), "ERROR")


def test_unknown_service_key_is_warning(good_stack):
    edit(good_stack / "komuta.yaml", "    workload: service\n", "    workload: service\n    tuhaf: 1\n")
    rep = run(good_stack)
    assert "UNKNOWN_KEY" in codes(rep, "WARNING") and rep.count("ERROR") == 0


# ---------------------------------------------------------------- sir taramasi

def _fake_telegram():
    return "1234567890" + ":" + "A" * 35


def test_telegram_token_detected(good_stack):
    (good_stack / "notes.txt").write_text("bot = " + _fake_telegram() + "\n")
    rep = run(good_stack)
    assert "SECRET_LEAK" in codes(rep, "ERROR")
    assert all(_fake_telegram() not in f.message for f in rep.items), "değer çıktıya sızmamalı"


@pytest.mark.parametrize("secret", [
    "sk-" + "a1B2c3D4" * 4,
    "ghp_" + "a1B2c3D4e5" * 4,
    "AKIA" + "ABCDEFGHIJKLMNOP",
    "-----BEGIN " + "RSA PRIVATE KEY-----",
])
def test_known_secret_prefixes(good_stack, secret):
    (good_stack / "leak.txt").write_text(f"x {secret} y\n")
    assert "SECRET_LEAK" in codes(run(good_stack), "ERROR")


def test_ignore_marker_skips_line(good_stack):
    (good_stack / "doc.md").write_text("ornek " + _fake_telegram() + " <!-- stack-spec: ignore-secret -->\n")
    assert "SECRET_LEAK" not in codes(run(good_stack))


def test_no_secret_scan_flag(good_stack):
    (good_stack / "leak.txt").write_text(_fake_telegram() + "\n")
    assert "SECRET_LEAK" not in codes(run(good_stack, secret_scan=False))


def test_email_is_warning_example_domain_ok(good_stack):
    (good_stack / "a.txt").write_text("iletisim: kisi@" + "gmail.com\n")
    assert "EMAIL_FOUND" in codes(run(good_stack), "WARNING")
    (good_stack / "a.txt").write_text("iletisim: kisi@example.com\n")
    assert "EMAIL_FOUND" not in codes(run(good_stack))


def test_chat_id_in_manifest_and_text(good_stack):
    edit(good_stack / "komuta.yaml", "      - name: LOG_LEVEL\n        value: info\n",
         "      - name: LOG_LEVEL\n        value: info\n      - name: ADMIN_CHAT_ID\n        value: \"" + "9" * 9 + "\"\n")
    assert "CHAT_ID_VALUE" in codes(run(good_stack), "ERROR")


def test_env_example_real_values(good_stack):
    p = good_stack / ".env.example"
    text = p.read_text()
    p.write_text(text.replace("BRIDGE_TOKEN=", "BRIDGE_TOKEN=" + "q" * 30, 1) + "ALLOWED_CHAT_IDS=" + "7" * 9 + "\n")
    c = codes(run(good_stack), "ERROR")
    assert "ENV_EXAMPLE_SECRET" in c and "CHAT_ID_VALUE" in c


def test_env_example_empty_and_changeme_ok(good_stack):
    p = good_stack / ".env.example"
    p.write_text(p.read_text() + "OPENAI_API_KEY=changeme\nBOT_TOKEN=\n")
    assert "ENV_EXAMPLE_SECRET" not in codes(run(good_stack))


def test_access_paths_forward_identity_notes_outputs_ok(good_stack):
    edit(good_stack / "komuta.yaml", "services:\n",
         "notes: |\n  Panele /ui ekleyin.\noutputs:\n  - label: Panel\n    value: \"{{services.x.url}}ui/\"\nservices:\n")
    assert "NOTES_INVALID" not in codes(run(good_stack), "ERROR")
    assert "OUTPUTS_INVALID" not in codes(run(good_stack), "ERROR")
    assert "UNKNOWN_TOP_KEY" not in codes(run(good_stack), "ERROR")


def test_outputs_must_be_a_list(good_stack):
    edit(good_stack / "komuta.yaml", "services:\n", "outputs:\n  panel: x\nservices:\n")
    assert "OUTPUTS_INVALID" in codes(run(good_stack), "ERROR")


# ---------------------------------------------------------------- CLI

def _cli(*args):
    return subprocess.run([sys.executable, str(VALIDATOR), *args], capture_output=True, text=True)


def test_cli_exit_codes(good_stack):
    assert _cli(str(good_stack)).returncode == 0
    (good_stack / "LICENSE").unlink()
    assert _cli(str(good_stack)).returncode == 1


def test_cli_strict_turns_warnings_into_failure(good_stack):
    (good_stack / "docker-compose.yml").unlink()
    assert "FILE_RECOMMENDED" in codes(run(good_stack), "WARNING")
    assert _cli(str(good_stack)).returncode == 0
    assert _cli(str(good_stack), "--strict").returncode == 1


def test_cli_json_output(good_stack):
    import json
    out = _cli(str(good_stack), "--format", "json")
    data = json.loads(out.stdout)
    assert data["ok"] is True and data["errors"] == 0


def test_cli_missing_path():
    assert _cli("/yok/boyle/yol").returncode == 1


# ---------------------------------------------------------------- yardimcilar (manifest iskeletleri)

_HEAD = """version: 1
name: demo-stack
target:
  project: demo
  region: Germany-East
  connections:
    git: baglanti
apply:
  createMissingProject: false
"""


def _svc(name, public, extra=""):
    net = "    network:\n      public: true\n" if public else ""
    ports = "    ports:\n      - containerPort: 8080\n        primary: true\n" if public else ""
    return (f"  - name: {name}\n    workload: service\n    source:\n      repository: https://github.com/acme/demo.git\n"
            f"      branch: main\n    build:\n      strategy: dockerfile\n      dockerfile: Dockerfile\n"
            f"    compute:\n      plan: dz-dev\n{ports}{net}{extra}")


def _two_service_manifest(web_public, shared_disk=False):
    disk = "    storage:\n      - name: ortak\n        mountPath: /d\n        plan: storage-free\n" if shared_disk else ""
    env = ("    env:\n      - name: WEB_URL\n        valueFrom:\n          service:\n            name: web\n            property: url\n")
    return _HEAD + "services:\n" + _svc("web", web_public, disk) + _svc("worker", False, env + disk)


def _addon_manifest(sensitive):
    flag = "        sensitive: true\n" if sensitive else ""
    extra = ("    env:\n      - name: DB_PASSWORD\n" + flag +
             "        valueFrom:\n          addon:\n            name: db\n            property: password\n")
    return (_HEAD + "addons:\n  - name: db\n    type: postgres\n    plan: postgres-512m\nservices:\n"
            + _svc("api", False, extra))


def _job_manifest(kind):
    return (_HEAD + "services:\n  - name: isci\n    workload: " + kind +
            "\n    source:\n      repository: https://github.com/acme/demo.git\n      branch: main\n"
            "    build:\n      strategy: dockerfile\n      dockerfile: Dockerfile\n"
            "    compute:\n      plan: dz-nano\n")
