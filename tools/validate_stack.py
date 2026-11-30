#!/usr/bin/env python3
"""validate_stack.py - Komuta stack yerel on dogrulayicisi.

EN: Offline pre-flight checker for a Komuta stack directory or a single
komuta.yaml. It checks required files, manifest shape and rules, placeholders
and secret leaks. It does NOT replace the server-side `komuta_validate_stack`
(Komuta MCP) or the console plan step; it catches the common mistakes early.
The komuta-stack-kit (stack_kit/, plugins/) is OPTIONAL and its structure is never checked
(the secret scan still reads every file). A stack is deployable with komuta.yaml +
Dockerfile; this validator also expects README.md (English), README.tr.md (Turkish),
LICENSE and .env.example.

Kullanim:
    python tools/validate_stack.py <dizin|dosya.yaml> [--allow-placeholders]
                                   [--strict] [--format text|json]
                                   [--no-secret-scan] [--console]

Cikis kodu: 0 = hata yok, 1 = hata var (veya --strict ile uyari var), 2 = kullanim hatasi.
Bagimlilik: yalniz PyYAML.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Iterable

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.stderr.write("PyYAML gerekli: pip install -r requirements.txt\n")
    raise SystemExit(2)

ERROR, WARNING, INFO = "ERROR", "WARNING", "INFO"

MAX_MANIFEST_BYTES = 1024 * 1024
TOP_LEVEL_KEYS = {"version", "name", "target", "apply", "secrets", "addons", "uses", "services", "domains", "notes", "outputs"}
TARGET_KEYS = {"project", "region", "envGroup", "deploymentTarget", "connections"}
APPLY_KEYS = {"prune", "createMissingProject", "maxParallel", "adoptExisting", "failurePolicy", "adoptResources"}
SERVICE_KEYS = {
    "name", "workload", "source", "build", "compute", "ports", "network", "access", "env",
    "storage", "health", "autoDeploy", "rollout", "security", "bandwidth", "schedule", "execution",
}
SECRET_SOURCES = {"prompt", "existing", "generate"}
WORKLOADS = {"service", "job", "cronjob"}
COMPUTE_PLANS = {"dz-nano", "dz-dev", "dz-standard", "dz-premium"}
PROBE_TYPES = {"httpGet", "tcpSocket", "exec"}
PROBE_NAMES = {"readiness", "liveness", "startup"}
ADDON_TYPES = {"postgres", "valkey", "rabbitmq"}
ADDON_PROPERTIES = {"host", "port", "database", "user", "password", "connectionString", "caCert"}
SERVICE_PROPERTIES = {"url", "host", "internalUrl", "internalHost"}
INTERNAL_PROPERTIES = {"internalUrl", "internalHost"}
ACCESS_KEYS = {"signIn", "organization", "allowIps", "forwardIdentity", "paths"}
BATCH_FORBIDDEN = ("storage", "health", "ports", "rollout", "access")
NAME_RE = re.compile(r"^[a-z][a-z0-9-]{1,38}[a-z0-9]$")

SENSITIVE_NAME_RE = re.compile(
    r"(^|_)(TOKEN|SECRET|PASSWORD|PASSWD|API_?KEY|PRIVATE_KEY|ACCESS_KEY|CREDENTIALS?)S?(_|$)"
    r"|(TOKEN|SECRET|PASSWORD|APIKEY|API_KEY)$"
)
CHAT_ID_NAME_RE = re.compile(r"(^|_)(ADMIN_CHAT_ID|ALLOWED_CHAT_IDS?|CHAT_IDS?)$")
CHAT_ID_VALUE_RE = re.compile(r"^\s*-?\d{5,}(\s*,\s*-?\d{5,})*\s*$")
PLACEHOLDER_RE = re.compile(r"<[A-Za-z0-9ÇĞİÖŞÜçğıöşü_.\- /]+>")
README_PLACEHOLDER_RE = re.compile(r"<[A-ZÇĞİÖŞÜ][A-ZÇĞİÖŞÜ0-9 _-]+>")
GUID_RE = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")
SAFE_VALUE_RE = re.compile(r"^(|<[^<>]*>|\.\.\.|change[-_]?me|x{3,}|your[-_].*|example.*|changeit)$", re.IGNORECASE)
IGNORE_MARK = "stack-spec: ignore-secret"

SECRET_PATTERNS: list[tuple[str, re.Pattern[str], str]] = [
    ("telegram-bot-token", re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b"), ERROR),
    ("sk-anahtar", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"), ERROR),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{30,}"), ERROR),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b"), ERROR),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"), ERROR),
    ("ozel-anahtar-blogu", re.compile(r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----"), ERROR),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}"), ERROR),
]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})")
SAFE_EMAIL_DOMAINS = ("example.com", "example.org", "example.net", "localhost")
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
SCAN_MAX_BYTES = 1024 * 1024


@dataclass
class Finding:
    severity: str
    code: str
    file: str
    path: str
    message: str

    def render(self) -> str:
        where = self.file + (f" {self.path}" if self.path else "")
        return f"{self.severity:<7} {self.code:<28} {where}: {self.message}"


class Report:
    def __init__(self) -> None:
        self.items: list[Finding] = []

    def add(self, severity: str, code: str, file: str, path: str, message: str) -> None:
        self.items.append(Finding(severity, code, file, path, message))

    def err(self, code: str, file: str, path: str, message: str) -> None:
        self.add(ERROR, code, file, path, message)

    def warn(self, code: str, file: str, path: str, message: str) -> None:
        self.add(WARNING, code, file, path, message)

    def info(self, code: str, file: str, path: str, message: str) -> None:
        self.add(INFO, code, file, path, message)

    def count(self, severity: str) -> int:
        return sum(1 for f in self.items if f.severity == severity)


# --------------------------------------------------------------------------- YAML

class DuplicateKeyError(yaml.YAMLError):
    pass


class _StrictLoader(yaml.SafeLoader):
    pass


def _construct_mapping(loader: _StrictLoader, node: yaml.MappingNode, deep: bool = False) -> dict:
    seen: set[Any] = set()
    for key_node, _ in node.value:
        key = loader.construct_object(key_node, deep=True)
        if key in seen:
            raise DuplicateKeyError(f"yinelenen anahtar: {key!r} (satir {key_node.start_mark.line + 1})")
        seen.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node, deep)


_StrictLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping)


def load_manifest(text: str, fname: str, rep: Report) -> Any | None:
    """Sunucu ayristiricisinin reddettiklerini (coklu belge, etiket, capa, yinelenen anahtar) hata sayar."""
    if not text.strip():
        rep.err("MANIFEST_EMPTY", fname, "", "dosya bos")
        return None
    if len(text.encode("utf-8")) > MAX_MANIFEST_BYTES:
        rep.err("MANIFEST_TOO_LARGE", fname, "", "dosya 1 MiB sinirini asiyor")
        return None
    try:
        docs = 0
        for ev in yaml.parse(text, Loader=yaml.SafeLoader):
            if isinstance(ev, yaml.DocumentStartEvent):
                docs += 1
            if isinstance(ev, yaml.AliasEvent) or getattr(ev, "anchor", None):
                rep.err("YAML_ANCHOR", fname, "", "YAML capa/alias (&, *) yasak")
                return None
            if getattr(ev, "tag", None):
                rep.err("YAML_TAG", fname, "", f"YAML etiketi yasak: {ev.tag}")
                return None
        if docs > 1:
            rep.err("YAML_MULTI_DOC", fname, "", "tek YAML belgesi olmali (--- ile birden fazla belge var)")
            return None
        return yaml.load(text, Loader=_StrictLoader)
    except yaml.YAMLError as exc:
        msg = str(exc).splitlines()[0] if str(exc) else exc.__class__.__name__
        rep.err("YAML_PARSE", fname, "", f"YAML ayristirilamadi: {msg}")
        return None


def walk_strings(obj: Any, path: str = "") -> Iterable[tuple[str, str]]:
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk_strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_strings(v, f"{path}[{i}]")


# --------------------------------------------------------------------------- console paste flow
# The Komuta console asks for whatever a pasted/uploaded komuta.yaml leaves open before it creates the plan
# (project, Git/registry connection, repository, any other `<name>` placeholder). These rules mirror what the console
# reads, so the validator can show the questions and warn about shapes the console would misread.

CONSOLE_PLACEHOLDER_RE = re.compile(r"<([A-Za-z][A-Za-z0-9 _.-]{0,62})>")
_CONSOLE_KEY_LINE = re.compile(r"^(?:-\s+)?([A-Za-z_][\w-]*)\s*:")
_CONSOLE_KEY_VALUE = re.compile(r"^(\s*(?:-\s+)?[A-Za-z_][\w-]*\s*:\s+)(.*?)(\s+#.*)?$")
_CONSOLE_KIND_BY_PATH = {
    "target.project": "project",
    "target.connections.git": "git",
    "target.connections.registry": "registry",
}
_CONSOLE_REPOSITORY_PATH = "services.source.repository"
_CONSOLE_KIND_ORDER = ("project", "git", "registry", "repository", "text")


def _unquote(value: str) -> str:
    v = value.strip()
    return v[1:-1] if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'" else v


def console_lines(text: str) -> list[tuple[int, str, str | None, str | None]]:
    """``(line index, line, dotted key path, service name)`` for every non-comment line, read by indentation the way
    the console reads it. Lines inside a ``|`` / ``>`` block are text (path ``None``)."""
    out: list[tuple[int, str, str | None, str | None]] = []
    parents: list[tuple[int, str]] = []
    item: str | None = None
    block: int | None = None
    for index, line in enumerate(re.split(r"\r?\n", text)):
        trimmed = line.lstrip()
        if not trimmed:
            continue
        indent = len(line) - len(trimmed)
        if block is not None and indent > block:
            out.append((index, line, None, item))
            continue
        block = None
        if trimmed.startswith("#"):
            continue
        m = _CONSOLE_KEY_LINE.match(trimmed)
        path: str | None = None
        if m:
            key_indent = indent + (len(trimmed) - len(trimmed[1:].lstrip())) if trimmed.startswith("-") else indent
            while parents and parents[-1][0] >= key_indent:
                parents.pop()
            path = ".".join([k for _, k in parents] + [m.group(1)])
            parents.append((key_indent, m.group(1)))
            kv = _CONSOLE_KEY_VALUE.match(line)
            if len(parents) == 2 and trimmed.startswith("-"):
                item = None
            if len(parents) == 2 and m.group(1) == "name":
                item = _unquote(kv.group(2) if kv else "") or None
            if re.fullmatch(r"[|>][-+0-9]*", kv.group(2) if kv else ""):
                block = key_indent
        out.append((index, line, path, item))
    return out


def _console_value_at(data: Any, path: tuple[str, ...]) -> Any:
    node = data
    for key in path:
        if isinstance(node, dict):
            node = node.get(key)
        else:
            return None
    return node


def console_choices(text: str, doc: Any) -> list[dict[str, Any]]:
    """What the console asks before it plans, in its order: values the manifest leaves out, then placeholders."""
    fields: dict[str, dict[str, Any]] = {}
    for _index, line, path, item in console_lines(text):
        kv = _CONSOLE_KEY_VALUE.match(line)
        value = kv.group(2) if kv else None
        if path == _CONSOLE_REPOSITORY_PATH and value and CONSOLE_PLACEHOLDER_RE.search(value):
            f = fields.get(value)
            if f is None:
                fields[value] = {"kind": "repository", "token": value, "name": item or ""}
            elif item and item not in f["name"].split(", "):
                f["name"] = f"{f['name']}, {item}" if f["name"] else item
            continue
        for m in CONSOLE_PLACEHOLDER_RE.finditer(line):
            kind = _CONSOLE_KIND_BY_PATH.get(path or "", "text")
            f = fields.get(m.group(0))
            if f is None:
                fields[m.group(0)] = {"kind": kind, "token": m.group(0), "name": m.group(1).strip()}
            elif f["kind"] == "text" and kind != "text":
                f["kind"] = kind
    omitted: list[dict[str, Any]] = []
    if isinstance(doc, dict):
        target = doc.get("target")
        if target is None or isinstance(target, dict):
            services = doc.get("services") if isinstance(doc.get("services"), list) else []
            builds = any(str(_console_value_at(sv, ("build", "strategy")) or "").lower() != "image" for sv in services)
            connections = _console_value_at(doc, ("target", "connections"))
            for path_t, kind, for_builds in ((("target", "project"), "project", False),
                                             (("target", "connections", "git"), "git", True),
                                             (("target", "connections", "registry"), "registry", True)):
                if for_builds:
                    if not builds:
                        continue
                    if connections is not None and not isinstance(connections, dict):
                        continue
                v = _console_value_at(doc, path_t)
                if v is None or (isinstance(v, str) and not v.strip()):
                    omitted.append({"kind": kind, "token": ".".join(path_t), "name": path_t[-1], "omitted": True})
    allc = omitted + list(fields.values())
    return sorted(allc, key=lambda c: _CONSOLE_KIND_ORDER.index(c["kind"]))


def check_console_flow(text: str, doc: Any, fname: str, rep: "Report") -> None:
    """Warnings for shapes the console would misread when the file is pasted."""
    for index, line, path, _item in console_lines(text):
        if path is None:
            continue
        kv = _CONSOLE_KEY_VALUE.match(line)
        comment = kv.group(3) if kv and kv.group(3) else ""
        if comment and CONSOLE_PLACEHOLDER_RE.search(comment):
            rep.warn("CONSOLE_COMMENT_PLACEHOLDER", fname, f"satir {index + 1}",
                     "satir sonu yorumunda <...> var; konsol bunu da yer tutucu sayip gereksiz soru sorar "
                     "(yorumu ayri bir satira tasi ya da <...> yerine {...} yaz)")
    for path, value in walk_strings(doc):
        for m in PLACEHOLDER_RE.finditer(value):
            if not CONSOLE_PLACEHOLDER_RE.fullmatch(m.group(0)):
                rep.warn("CONSOLE_PLACEHOLDER_SHAPE", fname, path,
                         f"`{m.group(0)}` konsolun tanidigi yer tutucu degil (yalniz ASCII harfle baslayan, harf/rakam/"
                         "bosluk/_/./- iceren, en cok 63 karakter); konsol sormaz, plan bu degerle basarisiz olabilir")


def format_console_choices(choices: list[dict[str, Any]]) -> str:
    if not choices:
        return "konsol hicbir sey sormaz (yer tutucu ve eksik hedef degeri yok)"
    labels = {"project": "proje secici", "git": "Git baglantisi secici", "registry": "registry baglantisi secici",
              "repository": "repo secici (Git baglantisinin listesinden)", "text": "serbest metin (bos birakilabilir)"}
    rows = []
    for c in choices:
        extra = " [YAML'da yazilmamis, target altina eklenir]" if c.get("omitted") else ""
        who = f" ({c['name']})" if c["kind"] == "repository" and c["name"] else ""
        rows.append(f"  - {labels[c['kind']]}: {c['token']}{who}{extra}")
    return "\n".join(rows)


# --------------------------------------------------------------------------- manifest rules

def _as_list(rep: Report, fname: str, parent: dict, key: str, where: str) -> list | None:
    val = parent.get(key)
    if val is None:
        return None
    if isinstance(val, dict):
        rep.err("LIST_NOT_MAP", fname, where, f"`{key}` LISTE olmali, harita (anahtar: deger) degil. Her girdi kendi `name:` alanini tasir")
        return None
    if not isinstance(val, list):
        rep.err("LIST_EXPECTED", fname, where, f"`{key}` liste olmali")
        return None
    return val


def check_manifest(doc: Any, fname: str, rep: Report, allow_placeholders: bool) -> None:
    if not isinstance(doc, dict):
        rep.err("ROOT_NOT_MAP", fname, "", "kok bir harita olmali (version, name, target, services ...)")
        return

    for key in doc:
        if key not in TOP_LEVEL_KEYS:
            hint = " (`stack:` sarmalayicisi yok; alanlar kokte duz yazilir)" if key == "stack" else ""
            rep.err("UNKNOWN_TOP_KEY", fname, key, f"taninmayan ust duzey alan `{key}`{hint}. Izinli: {', '.join(sorted(TOP_LEVEL_KEYS))}")

    notes = doc.get("notes")
    if notes is not None and (not isinstance(notes, str) or len(notes) > 4000):
        rep.err("NOTES_INVALID", fname, "notes", "`notes` en cok 4000 karakterlik duz metin olmali")
    outs = doc.get("outputs")
    if outs is not None:
        if not isinstance(outs, list) or len(outs) > 20 or not all(
                isinstance(o, dict) and isinstance(o.get("label"), str) and isinstance(o.get("value"), str)
                and len(o["label"]) <= 80 and len(o["value"]) <= 500 for o in outs):
            rep.err("OUTPUTS_INVALID", fname, "outputs", "`outputs` en cok 20 girdili LISTE: `- label:` (<=80) + `value:` (<=500)")

    if doc.get("version") != 1 or isinstance(doc.get("version"), bool):
        rep.err("VERSION", fname, "version", "kokte duz `version: 1` (tam sayi) olmali")
    name = doc.get("name")
    if not isinstance(name, str) or not name:
        rep.err("NAME_MISSING", fname, "name", "kokte `name:` (Stack adi) gerekli")
    elif not allow_placeholders and not NAME_RE.match(name):
        rep.warn("NAME_FORMAT", fname, "name", "Stack adi kucuk harf-rakam-tire (kebab) olmali, 3-40 karakter")

    _check_target(doc.get("target"), fname, rep)
    _check_apply(doc.get("apply"), fname, rep)

    secrets = _as_list(rep, fname, doc, "secrets", "secrets") or []
    addons = _as_list(rep, fname, doc, "addons", "addons") or []
    services = _as_list(rep, fname, doc, "services", "services")
    domains = _as_list(rep, fname, doc, "domains", "domains") or []
    uses = doc.get("uses")

    secret_names = _check_secrets(secrets, fname, rep)
    addon_names = _check_addons(addons, fname, rep)
    if uses is not None:
        for a in _used_addons(uses, fname, rep):
            if a in addon_names:
                rep.err("USE_ADOPT_CONFLICT", fname, f"uses.addons[{a}]", f"`{a}` hem addons hem uses.addons altinda")
            addon_names.add(a)

    if services is None:
        if "services" not in doc:
            rep.err("SERVICES_MISSING", fname, "services", "en az bir servis gerekli")
        return
    if not services:
        rep.err("SERVICES_EMPTY", fname, "services", "services bos olamaz")
        return

    svc_by_name: dict[str, dict] = {}
    for i, svc in enumerate(services):
        if isinstance(svc, dict) and isinstance(svc.get("name"), str):
            if svc["name"] in svc_by_name:
                rep.err("DUPLICATE_NAME", fname, f"services[{i}].name", f"yinelenen servis adi: {svc['name']}")
            svc_by_name[svc["name"]] = svc

    used_secrets: set[str] = set()
    storage_owner: dict[str, str] = {}
    for i, svc in enumerate(services):
        _check_service(svc, i, fname, rep, secret_names, addon_names, svc_by_name, used_secrets, storage_owner, allow_placeholders)

    for s in sorted(secret_names - used_secrets):
        rep.warn("SECRET_UNUSED", fname, f"secrets[{s}]", f"`{s}` tanimli ama hicbir env valueFrom.secret ile kullanilmiyor")

    _check_domains(domains, fname, rep, svc_by_name)

    for path, value in walk_strings(doc):
        if GUID_RE.search(value):
            rep.err("PLATFORM_GUID", fname, path, "platform GUID'i yasak; her referans bir ADdir (proje, baglanti, plan ...)")
        if PLACEHOLDER_RE.search(value):
            if allow_placeholders:
                rep.info("PLACEHOLDER", fname, path, "yer tutucu dolu (sablon modu)")
            else:
                rep.err("PLACEHOLDER", fname, path, "yer tutucu (<...>) doldurulmamis")


def _check_target(target: Any, fname: str, rep: Report) -> None:
    if not isinstance(target, dict):
        rep.err("TARGET_MISSING", fname, "target", "`target:` (project, region, connections) gerekli")
        return
    for k in target:
        if k not in TARGET_KEYS:
            rep.warn("UNKNOWN_KEY", fname, f"target.{k}", "yerel dogrulayici bu alani tanimiyor; komuta_validate_stack ile teyit et")
    if not target.get("project"):
        rep.err("TARGET_PROJECT", fname, "target.project", "`target.project` gerekli (panelde ONCEDEN olusturulmus proje adi)")
    if not target.get("region"):
        rep.warn("TARGET_REGION", fname, "target.region", "`target.region` yazilmamis (orn. Germany-East)")
    conns = target.get("connections")
    if not isinstance(conns, dict) or not conns.get("git"):
        rep.warn("TARGET_CONNECTION", fname, "target.connections.git", "Git baglantisinin ADI yazilmamis")


def _check_apply(apply: Any, fname: str, rep: Report) -> None:
    if apply is None:
        rep.warn("CREATE_MISSING_PROJECT_DEFAULT", fname, "apply", "`apply.createMissingProject: false` acikca yazilmali (varsayilan true; apply'da proje yaratma adaptoru yok, kosu ortasinda patlar)")
        return
    if not isinstance(apply, dict):
        rep.err("APPLY_SHAPE", fname, "apply", "`apply` bir harita olmali")
        return
    for k in apply:
        if k not in APPLY_KEYS:
            rep.warn("UNKNOWN_KEY", fname, f"apply.{k}", "yerel dogrulayici bu alani tanimiyor")
    cmp_ = apply.get("createMissingProject")
    if cmp_ is True:
        rep.err("CREATE_MISSING_PROJECT", fname, "apply.createMissingProject", "`true` olamaz: Stack proje yaratamaz. Projeyi panelde olustur ve `false` yaz")
    elif cmp_ is None:
        rep.warn("CREATE_MISSING_PROJECT_DEFAULT", fname, "apply", "`createMissingProject: false` acikca yazilmali (varsayilan true)")


def _check_secrets(secrets: list, fname: str, rep: Report) -> set[str]:
    names: set[str] = set()
    for i, s in enumerate(secrets):
        p = f"secrets[{i}]"
        if not isinstance(s, dict) or not isinstance(s.get("name"), str):
            rep.err("SECRET_SHAPE", fname, p, "her sir `name:` tasiyan bir harita olmali")
            continue
        if s["name"] in names:
            rep.err("DUPLICATE_NAME", fname, p, f"yinelenen sir adi: {s['name']}")
        names.add(s["name"])
        if s.get("source") not in SECRET_SOURCES:
            rep.err("SECRET_SOURCE", fname, f"{p}.source", f"`source` {sorted(SECRET_SOURCES)} degerlerinden biri olmali")
        for k in ("value", "defaultValue"):
            if k in s:
                rep.err("SECRET_VALUE_NOT_ALLOWED", fname, f"{p}.{k}", "sir degeri manifest'te durmaz")
    return names


def _check_addons(addons: list, fname: str, rep: Report) -> set[str]:
    names: set[str] = set()
    for i, a in enumerate(addons):
        p = f"addons[{i}]"
        if not isinstance(a, dict) or not isinstance(a.get("name"), str):
            rep.err("ADDON_SHAPE", fname, p, "her addon `name:` tasiyan bir harita olmali")
            continue
        if a["name"] in names:
            rep.err("DUPLICATE_NAME", fname, p, f"yinelenen addon adi: {a['name']}")
        names.add(a["name"])
        if a.get("type") not in ADDON_TYPES:
            rep.err("ADDON_TYPE", fname, f"{p}.type", f"addon tipi {sorted(ADDON_TYPES)} olmali (opensearch henuz yok)")
        if not a.get("plan"):
            rep.err("ADDON_PLAN", fname, f"{p}.plan", "addon `plan:` (katalog adi) gerekli")
        net = a.get("network")
        if isinstance(net, dict) and net.get("access") == "public":
            rep.warn("ADDON_PUBLIC", fname, f"{p}.network.access", "addon internete aciliyor; bilincli bir karar olmali")
    return names


def _used_addons(uses: Any, fname: str, rep: Report) -> list[str]:
    out: list[str] = []
    if not isinstance(uses, dict):
        rep.err("USES_SHAPE", fname, "uses", "`uses` bir harita olmali (uses.addons listesi)")
        return out
    lst = uses.get("addons")
    if isinstance(lst, dict) or (lst is not None and not isinstance(lst, list)):
        rep.err("LIST_NOT_MAP", fname, "uses.addons", "`uses.addons` liste olmali")
        return out
    for i, a in enumerate(lst or []):
        if isinstance(a, dict) and isinstance(a.get("name"), str):
            out.append(a["name"])
            extra = set(a) - {"name", "type"}
            if extra:
                rep.err("USE_EXTRA_FIELD", fname, f"uses.addons[{i}]", f"yalniz name ve type yazilir; fazla: {sorted(extra)}")
            if a.get("type") not in ADDON_TYPES:
                rep.err("USE_TYPE_INVALID", fname, f"uses.addons[{i}].type", f"tip {sorted(ADDON_TYPES)} olmali")
        else:
            rep.err("USE_SHAPE", fname, f"uses.addons[{i}]", "girdi `name` ve `type` tasimali")
    return out


def _check_service(svc: Any, idx: int, fname: str, rep: Report, secret_names: set[str], addon_names: set[str],
                   svc_by_name: dict[str, dict], used_secrets: set[str], storage_owner: dict[str, str],
                   allow_placeholders: bool) -> None:
    p = f"services[{idx}]"
    if not isinstance(svc, dict):
        rep.err("SERVICE_SHAPE", fname, p, "servis bir harita olmali")
        return
    sname = svc.get("name")
    if not isinstance(sname, str):
        rep.err("SERVICE_NAME", fname, f"{p}.name", "servis `name:` gerekli")
        sname = f"#{idx}"
    elif not NAME_RE.match(sname) and not (allow_placeholders and PLACEHOLDER_RE.search(sname)):
        rep.warn("NAME_FORMAT", fname, f"{p}.name", "servis adi kucuk harf-rakam-tire (kebab), 3-40 karakter olmali")
    p = f"services[{sname}]"

    for k in svc:
        if k not in SERVICE_KEYS:
            if k == "image":
                rep.err("PREBUILT_IMAGE", fname, f"{p}.image", "hazir imaj stratejisi yok; servis kaynaktan (Dockerfile) build edilir")
            else:
                rep.warn("UNKNOWN_KEY", fname, f"{p}.{k}", "yerel dogrulayici bu alani tanimiyor; komuta_validate_stack ile teyit et")

    workload = svc.get("workload")
    if workload is None:
        rep.warn("WORKLOAD_MISSING", fname, f"{p}.workload", "`workload: service|job|cronjob` acikca yazilmali")
        workload = "service"
    elif workload not in WORKLOADS:
        rep.err("WORKLOAD_INVALID", fname, f"{p}.workload", f"`workload` {sorted(WORKLOADS)} olmali")
        workload = "service"
    batch = workload in ("job", "cronjob")

    source = svc.get("source")
    if not isinstance(source, dict) or not source.get("repository"):
        rep.err("SOURCE_REPOSITORY", fname, f"{p}.source.repository", "`source.repository` gerekli")
    elif not source.get("branch"):
        rep.warn("SOURCE_BRANCH", fname, f"{p}.source.branch", "`source.branch` yazilmamis")

    build = svc.get("build")
    if not isinstance(build, dict):
        rep.err("BUILD_MISSING", fname, f"{p}.build", "`build: {strategy: dockerfile, dockerfile: ...}` gerekli")
    else:
        if build.get("strategy") != "dockerfile":
            rep.err("PREBUILT_IMAGE", fname, f"{p}.build.strategy", "yalniz `strategy: dockerfile` kullanilabilir (hazir imaj stratejisi yok)")
        if "image" in build:
            rep.err("PREBUILT_IMAGE", fname, f"{p}.build.image", "`build.image` tanimsiz alan; hazir imaj kullanilamaz")

    compute = svc.get("compute")
    if not isinstance(compute, dict):
        rep.err("COMPUTE_MISSING", fname, f"{p}.compute", "`compute.plan` gerekli")
    else:
        if "package" in compute:
            rep.err("COMPUTE_PACKAGE", fname, f"{p}.compute.package", "`compute.package` yok; dogrusu `compute.plan: <paket adi>`")
        plan = compute.get("plan")
        if not plan:
            rep.err("COMPUTE_PLAN", fname, f"{p}.compute.plan", "`compute.plan` (paket ADI, orn. dz-dev) gerekli")
        elif isinstance(plan, str) and plan not in COMPUTE_PLANS and not PLACEHOLDER_RE.search(plan):
            rep.warn("PLAN_UNKNOWN", fname, f"{p}.compute.plan", f"`{plan}` bilinen paket degil ({', '.join(sorted(COMPUTE_PLANS))}); kataloga bak")
        _check_replicas(compute.get("replicas"), batch, fname, rep, p)

    ports = svc.get("ports")
    port_numbers: set[int] = set()
    if ports is not None:
        if not isinstance(ports, list):
            rep.err("LIST_EXPECTED", fname, f"{p}.ports", "`ports` liste olmali")
        else:
            primaries = 0
            for j, pt in enumerate(ports):
                if not isinstance(pt, dict) or not isinstance(pt.get("containerPort"), int) or isinstance(pt.get("containerPort"), bool):
                    rep.err("PORT_SHAPE", fname, f"{p}.ports[{j}]", "port `containerPort` (tam sayi) tasimali")
                    continue
                if not 1 <= pt["containerPort"] <= 65535:
                    rep.err("PORT_RANGE", fname, f"{p}.ports[{j}].containerPort", "port 1-65535 araliginda olmali")
                port_numbers.add(pt["containerPort"])
                primaries += 1 if pt.get("primary") else 0
            if len(ports) > 1 and primaries != 1:
                rep.warn("PORT_PRIMARY", fname, f"{p}.ports", "birden fazla portta tam olarak biri `primary: true` olmali")

    network = svc.get("network")
    public = isinstance(network, dict) and network.get("public") is True
    if network is not None and not isinstance(network, dict):
        rep.err("NETWORK_SHAPE", fname, f"{p}.network", "`network` bir harita olmali")
    if public and not batch and not ports:
        rep.err("PUBLIC_NO_PORT", fname, f"{p}.network.public", "public servis en az bir `ports` girdisi ister")

    if batch:
        for key in BATCH_FORBIDDEN:
            if key in svc:
                code = {"ports": "PORTS_WORKLOAD_UNSUPPORTED", "storage": "STORAGE_WORKLOAD_UNSUPPORTED",
                        "health": "HEALTH_WORKLOAD_UNSUPPORTED", "rollout": "ROLLOUT_WORKLOAD_UNSUPPORTED",
                        "access": "ACCESS_WORKLOAD_UNSUPPORTED"}[key]
                rep.err(code, fname, f"{p}.{key}", f"`{workload}` workload'unda `{key}` yasak")
        if public:
            rep.err("PUBLIC_NETWORK_WORKLOAD_UNSUPPORTED", fname, f"{p}.network.public", f"`{workload}` workload'unda `network.public: true` yasak")
        if isinstance(network, dict) and network.get("routes"):
            rep.err("ROUTES_WORKLOAD_UNSUPPORTED", fname, f"{p}.network.routes", f"`{workload}` workload'unda route yasak")
        if isinstance(compute, dict) and compute.get("replicas") is not None:
            rep.err("REPLICAS_WORKLOAD_UNSUPPORTED", fname, f"{p}.compute.replicas", f"`{workload}` workload'unda `compute.replicas` yasak")
    if workload == "cronjob":
        sched = svc.get("schedule")
        cron = sched.get("cron") if isinstance(sched, dict) else None
        if not isinstance(cron, str) or not cron.strip():
            rep.err("SCHEDULE_REQUIRED", fname, f"{p}.schedule.cron", "cronjob `schedule.cron` ister")
        elif len(cron.split()) != 5:
            rep.warn("CRON_FIELDS", fname, f"{p}.schedule.cron", "cron ifadesi 5 alanli olmali (dk saat gun ay haftanin-gunu)")
    else:
        if "schedule" in svc:
            rep.err("SCHEDULE_NOT_ALLOWED", fname, f"{p}.schedule", "yalniz cronjob `schedule` tasir")
        if workload == "service" and "execution" in svc:
            rep.err("EXECUTION_NOT_ALLOWED", fname, f"{p}.execution", "service workload'unda `execution` yok (yalniz job/cronjob)")

    _check_env(svc.get("env"), p, fname, rep, secret_names, addon_names, svc_by_name, used_secrets, sname)
    _check_storage(svc.get("storage"), p, fname, rep, sname, storage_owner)
    if not batch:
        _check_health(svc.get("health"), p, fname, rep, port_numbers)

    if "access" in svc and not batch:
        acc = svc["access"]
        if not isinstance(acc, dict):
            rep.err("ACCESS_SHAPE", fname, f"{p}.access", "`access` bir harita olmali")
        elif not public:
            rep.err("ACCESS_NEEDS_PUBLIC", fname, f"{p}.access", "`access` yalniz `network.public: true` servis icin")
        else:
            for key in acc:
                if key not in ACCESS_KEYS:
                    rep.err("ACCESS_UNKNOWN_KEY", fname, f"{p}.access.{key}", f"taninmayan `access` alani; izinli: {', '.join(sorted(ACCESS_KEYS))}")
            paths = acc.get("paths")
            if paths is not None:
                if not isinstance(paths, list) or not all(isinstance(x, dict) and isinstance(x.get("path"), str)
                                                           and str(x.get("path")).startswith("/") for x in paths):
                    rep.err("ACCESS_PATHS_SHAPE", fname, f"{p}.access.paths", "`paths` liste olmali: `- path: /ui` + `signIn: true`")
                elif acc.get("signIn") is True:
                    rep.err("ACCESS_PATH_REDUNDANT", fname, f"{p}.access.paths", "tum site `signIn: true` iken yol girdisi gereksiz")
            if acc.get("forwardIdentity") is True and not (acc.get("signIn") is True or (isinstance(paths, list) and paths)):
                rep.err("ACCESS_IDENTITY_NEEDS_SIGNIN", fname, f"{p}.access.forwardIdentity", "`forwardIdentity` icin sitede ya da bir yolda giris sart")


def _check_replicas(rep_cfg: Any, batch: bool, fname: str, rep: Report, p: str) -> None:
    if rep_cfg is None or batch:
        return
    q = f"{p}.compute.replicas"
    if not isinstance(rep_cfg, dict):
        rep.err("REPLICAS_MODE_INVALID", fname, q, "`replicas` bir harita olmali (mode: fixed|autoscale)")
        return
    mode = rep_cfg.get("mode")
    if mode == "fixed":
        if not isinstance(rep_cfg.get("count"), int) or rep_cfg["count"] < 1:
            rep.err("REPLICAS_RANGE_INVALID", fname, q, "`mode: fixed` icin `count` >= 1 olmali")
    elif mode == "autoscale":
        mn, mx = rep_cfg.get("min"), rep_cfg.get("max")
        if not (isinstance(mn, int) and isinstance(mx, int) and 1 <= mn <= mx):
            rep.err("REPLICAS_RANGE_INVALID", fname, q, "`mode: autoscale` icin 1 <= min <= max olmali")
    else:
        rep.err("REPLICAS_MODE_INVALID", fname, f"{q}.mode", "`mode` fixed veya autoscale olmali")


def _check_env(env: Any, p: str, fname: str, rep: Report, secret_names: set[str], addon_names: set[str],
               svc_by_name: dict[str, dict], used_secrets: set[str], sname: str) -> None:
    if env is None:
        return
    if isinstance(env, dict):
        rep.err("LIST_NOT_MAP", fname, f"{p}.env", "`env` LISTE olmali: `- name: X` + `value:` veya `valueFrom:`; `X: deger` haritasi gecersiz")
        return
    if not isinstance(env, list):
        rep.err("LIST_EXPECTED", fname, f"{p}.env", "`env` liste olmali")
        return
    seen: set[str] = set()
    for j, e in enumerate(env):
        q = f"{p}.env[{j}]"
        if not isinstance(e, dict) or not isinstance(e.get("name"), str):
            rep.err("ENV_SHAPE", fname, q, "env girdisi `name:` tasimali")
            continue
        n = e["name"]
        q = f"{p}.env[{n}]"
        if n in seen:
            rep.err("DUPLICATE_NAME", fname, q, f"yinelenen env adi: {n}")
        seen.add(n)
        has_value, has_from = "value" in e, "valueFrom" in e
        if has_value and has_from:
            rep.err("ENV_VALUE_CONFLICT", fname, q, "`value` ve `valueFrom` birlikte kullanilamaz")
        elif not has_value and not has_from:
            rep.err("ENV_VALUE_MISSING", fname, q, "`value` veya `valueFrom` gerekli")
        sensitive_name = bool(SENSITIVE_NAME_RE.search(n.upper()))
        if has_value:
            v = e["value"]
            if not isinstance(v, str):
                rep.warn("ENV_VALUE_TYPE", fname, f"{q}.value", "deger metin olmali; sayi/bool icin tirnak kullan (orn. \"8080\")")
            if (sensitive_name or e.get("sensitive") is True) and not (isinstance(v, str) and PLACEHOLDER_RE.fullmatch(v)):
                rep.err("SECRET_VALUE_NOT_ALLOWED", fname, f"{q}.value", f"`{n}` hassas bir ad: inline `value` yasak; `secrets` + `valueFrom.secret` kullan")
            if CHAT_ID_NAME_RE.search(n.upper()) and isinstance(v, str) and CHAT_ID_VALUE_RE.match(v):
                rep.err("CHAT_ID_VALUE", fname, f"{q}.value", f"`{n}` icin gercek bir chat id yazilmis (deger gosterilmez); bos birak, kullanici kendi girsin")
        if has_from:
            _check_value_from(e, q, n, sensitive_name, fname, rep, secret_names, addon_names, svc_by_name, used_secrets)


def _check_value_from(e: dict, q: str, name: str, sensitive_name: bool, fname: str, rep: Report,
                      secret_names: set[str], addon_names: set[str], svc_by_name: dict[str, dict],
                      used_secrets: set[str]) -> None:
    vf = e["valueFrom"]
    if not isinstance(vf, dict) or len(vf) != 1 or next(iter(vf)) not in ("secret", "addon", "service"):
        rep.err("VALUE_FROM_SHAPE", fname, f"{q}.valueFrom", "`valueFrom` tam olarak birini tasimali: secret | addon | service")
        return
    kind = next(iter(vf))
    ref = vf[kind]
    if kind == "secret":
        if not isinstance(ref, str):
            rep.err("VALUE_FROM_SHAPE", fname, f"{q}.valueFrom.secret", "`valueFrom.secret` bir sir ADI (metin) olmali")
            return
        used_secrets.add(ref)
        if ref not in secret_names:
            rep.err("SECRET_REFERENCE_NOT_FOUND", fname, f"{q}.valueFrom.secret", f"`{ref}` `secrets` altinda tanimli degil")
        if sensitive_name and e.get("sensitive") is not True:
            rep.warn("SENSITIVE_FLAG", fname, f"{q}.sensitive", "hassas adli env'e `sensitive: true` eklemek onerilir")
    elif kind == "addon":
        if not isinstance(ref, dict) or not isinstance(ref.get("name"), str):
            rep.err("VALUE_FROM_SHAPE", fname, f"{q}.valueFrom.addon", "`valueFrom.addon` {name, property} tasimali")
            return
        if ref["name"] not in addon_names:
            rep.err("ADDON_REFERENCE_NOT_FOUND", fname, f"{q}.valueFrom.addon.name", f"`{ref['name']}` addons veya uses.addons altinda tanimli degil")
        prop = ref.get("property")
        if prop not in ADDON_PROPERTIES:
            rep.err("ADDON_PROPERTY", fname, f"{q}.valueFrom.addon.property", f"property {sorted(ADDON_PROPERTIES)} olmali")
        if prop in ("password", "connectionString") and e.get("sensitive") is not True:
            rep.err("ADDON_PASSWORD_MUST_BE_SENSITIVE", fname, f"{q}.sensitive", "addon password/connectionString baglamasi `sensitive: true` ister")
    else:
        if not isinstance(ref, dict) or not isinstance(ref.get("name"), str):
            rep.err("VALUE_FROM_SHAPE", fname, f"{q}.valueFrom.service", "`valueFrom.service` {name, property} (baska Stack icin ayrica stack) tasimali")
            return
        if ref.get("property") not in SERVICE_PROPERTIES:
            rep.err("SERVICE_PROPERTY", fname, f"{q}.valueFrom.service.property", "property `url`, `host`, `internalUrl` veya `internalHost` olmali")
        if "stack" not in ref:
            target = svc_by_name.get(ref["name"])
            if target is None:
                rep.err("SERVICE_REFERENCE_NOT_FOUND", fname, f"{q}.valueFrom.service.name", f"`{ref['name']}` bu Stack'te yok (baska Stack ise `stack:` ekle)")
            else:
                tnet = target.get("network")
                if ref.get("property") in INTERNAL_PROPERTIES:
                    if target.get("workload") in ("job", "cronjob"):
                        rep.err("SERVICE_REFERENCE_NO_INTERNAL_ADDRESS", fname, f"{q}.valueFrom.service.name", f"`{ref['name']}` job/cronjob; ic adresi yok")
                elif not (isinstance(tnet, dict) and tnet.get("public") is True):
                    rep.err("SERVICE_REFERENCE_NOT_PUBLIC", fname, f"{q}.valueFrom.service.name", f"`{ref['name']}` `network.public: true` degil; ozel servisin adresi literal `value` olarak yazilir")
        elif not isinstance(ref["stack"], str) or not ref["stack"]:
            rep.err("SERVICE_REFERENCE_STACK", fname, f"{q}.valueFrom.service.stack", "`stack` baska Stack'in ADI (metin) olmali")


def _check_storage(storage: Any, p: str, fname: str, rep: Report, sname: str, owner: dict[str, str]) -> None:
    if storage is None:
        return
    if isinstance(storage, dict) or not isinstance(storage, list):
        rep.err("LIST_EXPECTED", fname, f"{p}.storage", "`storage` liste olmali")
        return
    paths: set[str] = set()
    for j, d in enumerate(storage):
        q = f"{p}.storage[{j}]"
        if not isinstance(d, dict) or not isinstance(d.get("name"), str):
            rep.err("STORAGE_SHAPE", fname, q, "disk `name:` tasimali")
            continue
        if not d.get("plan"):
            rep.err("STORAGE_PLAN", fname, f"{q}.plan", "disk `plan:` (orn. Free veya Small) gerekli")
        mp = d.get("mountPath")
        if not isinstance(mp, str) or not mp.startswith("/"):
            rep.err("STORAGE_MOUNT", fname, f"{q}.mountPath", "`mountPath` mutlak yol (/ ile) olmali")
        elif mp in paths:
            rep.err("STORAGE_MOUNT_DUPLICATE", fname, f"{q}.mountPath", f"ayni servis ayni yola iki disk baglayamaz: {mp}")
        else:
            paths.add(mp)
        prev = owner.get(d["name"])
        if prev and prev != sname:
            rep.err("STORAGE_SHARED", fname, q, f"disk `{d['name']}` hem `{prev}` hem `{sname}` tarafindan kullaniliyor; depolama servise ozeldir")
        owner[d["name"]] = sname


def _check_health(health: Any, p: str, fname: str, rep: Report, port_numbers: set[int]) -> None:
    if health is None:
        return
    if not isinstance(health, dict):
        rep.err("HEALTH_SHAPE", fname, f"{p}.health", "`health` bir harita olmali (readiness/liveness/startup)")
        return
    for k, probe in health.items():
        q = f"{p}.health.{k}"
        if k not in PROBE_NAMES:
            rep.err("PROBE_NAME", fname, q, "probe adi readiness, liveness veya startup olmali")
            continue
        if not isinstance(probe, dict):
            rep.err("PROBE_SHAPE", fname, q, "probe bir harita olmali")
            continue
        if probe.get("enabled") is False:
            continue
        t = probe.get("type")
        if t not in PROBE_TYPES:
            rep.err("PROBE_TYPE_INVALID", fname, f"{q}.type", "`type` httpGet, tcpSocket veya exec olmali (`http` degil)")
            continue
        port = probe.get("port")
        port_ok = isinstance(port, int) and not isinstance(port, bool) and 1 <= port <= 65535
        if t == "httpGet":
            if not probe.get("path") or not port_ok:
                rep.err("HTTP_PROBE_TARGET_REQUIRED", fname, q, "httpGet probe `path` VE `port` (1-65535) ister")
        elif t == "tcpSocket":
            if not port_ok:
                rep.err("TCP_PROBE_PORT_REQUIRED", fname, q, "tcpSocket probe `port` ister")
        elif t == "exec":
            cmd = probe.get("command")
            if not isinstance(cmd, list) or not cmd:
                rep.err("EXEC_PROBE_COMMAND_REQUIRED", fname, q, "exec probe `command` listesi ister")
        if t in ("httpGet", "tcpSocket") and port_ok and port_numbers and port not in port_numbers:
            rep.warn("PROBE_PORT_NOT_DECLARED", fname, f"{q}.port", f"probe portu {port}, `ports` icinde tanimli degil")


def _check_domains(domains: list, fname: str, rep: Report, svc_by_name: dict[str, dict]) -> None:
    for i, d in enumerate(domains):
        q = f"domains[{i}]"
        if not isinstance(d, dict) or not isinstance(d.get("hostname"), str) or not isinstance(d.get("service"), str):
            rep.err("DOMAIN_SHAPE", fname, q, "alan adi {hostname, service} tasimali")
            continue
        svc = svc_by_name.get(d["service"])
        if svc is None:
            rep.err("DOMAIN_SERVICE_NOT_FOUND", fname, q, f"servis `{d['service']}` bu Stack'te yok")
            continue
        net = svc.get("network")
        if not (isinstance(net, dict) and net.get("public") is True):
            rep.err("DOMAIN_REQUIRES_PUBLIC_SERVICE", fname, q, f"`{d['service']}` `network.public: true` degil")


# --------------------------------------------------------------------------- repo-level checks

REQUIRED_FILES = [
    ("README.md", "EN ana README"),
    ("README.tr.md", "TR README (README.md'nin Turkce cevirisi)"),
    ("komuta.yaml", "Komuta manifest"),
    ("LICENSE", "lisans"),
    (".env.example", "ornek ortam degiskenleri (gercek deger olmadan)"),
]
RECOMMENDED = [
    ("docker-compose.yml", "yerel calistirma"),
    ("tests", "testler"),
    ("docs", "belgeler"),
    (".gitignore", ".env'i git disinda tutar"),
]
README_TOPICS_TR = {"kurulum": "Kurulum", "komuta.yaml": "komuta.yaml", "guvenlik": "Guvenlik", "gelistir": "Gelistirici alani"}
README_TOPICS_EN = {"install": "Install/Setup", "security": "Security"}


def _fold(s: str) -> str:
    table = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    return s.translate(table).lower()


LEGACY_README = "README.en.md"
LEGACY_HELP = (
    "eski README duzeni (README.md = TR, README.en.md = EN). Tasi: `git mv README.md README.tr.md`, "
    "`git mv README.en.md README.md`, iki dosyanin basindaki dil gecis baglantilarini birbirine cevir "
    "(bkz. docs/README-STANDARD.md)"
)


def _is_legacy_layout(root: Path) -> bool:
    """Eski duzen: README.en.md var, README.tr.md yok VE README.md hala eski (TR) README: onun basindaki
    dil gecisi README.en.md'ye baglanir. README.md zaten Ingilizce ise (yarim tasima) eski duzen sayilmaz:
    README.tr.md eksik hatasi verilir ve kalan README.en.md ayrica uyarilir."""
    if not (root / LEGACY_README).exists() or (root / "README.tr.md").exists():
        return False
    readme = root / "README.md"
    if not readme.exists():
        return True
    head = "\n".join(readme.read_text(encoding="utf-8", errors="replace").splitlines()[:40])
    return LEGACY_README in head


def check_dir(root: Path, rep: Report, allow_placeholders: bool, secret_scan: bool) -> None:
    legacy = _is_legacy_layout(root)
    for fn, desc in REQUIRED_FILES:
        if legacy and fn == "README.tr.md":
            continue  # eski duzende hata degil; asagida tasima uyarisi verilir
        if not (root / fn).exists():
            rep.err("FILE_MISSING", fn, "", f"zorunlu dosya yok ({desc})")
    if legacy:
        rep.warn("README_LEGACY_LAYOUT", LEGACY_README, "", LEGACY_HELP)
    elif (root / LEGACY_README).exists():
        rep.warn("README_LEGACY_FILE", LEGACY_README, "",
                 "README.en.md artik kullanilmiyor (README.md Ingilizce, README.tr.md Turkce); icerigi README.md'ye tasi ve dosyayi sil")
    for fn, desc in RECOMMENDED:
        if not (root / fn).exists():
            rep.warn("FILE_RECOMMENDED", fn, "", f"onerilen dosya/klasor yok ({desc})")

    manifests = sorted([root / "komuta.yaml"] + list(root.glob("komuta.*.yaml"))) if (root / "komuta.yaml").exists() else sorted(root.glob("komuta.*.yaml"))
    docs: dict[str, Any] = {}
    for mf in manifests:
        text = mf.read_text(encoding="utf-8", errors="replace")
        doc = load_manifest(text, mf.name, rep)
        if doc is not None:
            docs[mf.name] = doc
            check_manifest(doc, mf.name, rep, allow_placeholders)
            check_console_flow(text, doc, mf.name, rep)
    for mfname, doc in docs.items():
        _check_dockerfiles(root, doc, mfname, rep)

    _check_env_example(root / ".env.example", rep, allow_placeholders)
    _check_readmes(root, rep, allow_placeholders)
    _check_dotenv(root, rep)
    if secret_scan:
        scan_secrets(root, rep)


def _check_dockerfiles(root: Path, doc: Any, mfname: str, rep: Report) -> None:
    if not isinstance(doc, dict) or not isinstance(doc.get("services"), list):
        return
    checked: set[str] = set()
    for svc in doc["services"]:
        if not isinstance(svc, dict) or not isinstance(svc.get("build"), dict):
            continue
        df = svc["build"].get("dockerfile", "Dockerfile")
        if not isinstance(df, str) or df in checked or PLACEHOLDER_RE.search(df):
            continue
        checked.add(df)
        f = root / df
        if not f.is_file():
            rep.err("DOCKERFILE_MISSING", mfname, f"services[{svc.get('name')}].build.dockerfile", f"`{df}` bulunamadi")
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        if not re.search(r"^\s*FROM\s", text, re.MULTILINE | re.IGNORECASE):
            rep.err("DOCKERFILE_NO_FROM", df, "", "Dockerfile'da FROM yok")
        for m in re.finditer(r"--platform=(\S+)", text):
            if "amd64" not in m.group(1) and "$" not in m.group(1):
                rep.warn("DOCKERFILE_PLATFORM", df, "", f"imaj yalniz linux/amd64 calisir; `--platform={m.group(1)}` sorun cikarabilir")


def _is_safe_assignment(key: str, value: str) -> bool:
    v = value.strip().strip("'\"")
    return bool(SAFE_VALUE_RE.match(v))


def _check_env_example(path: Path, rep: Report, allow_placeholders: bool) -> None:
    if not path.exists():
        return
    for n, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.replace("export ", "").strip()
        value = value.strip()
        if IGNORE_MARK in raw:
            continue
        v = value.strip("'\"")
        if PLACEHOLDER_RE.fullmatch(v):
            if not allow_placeholders:
                rep.warn("PLACEHOLDER", ".env.example", f"satir {n}", f"`{key}` yer tutucu birakilmis; bos veya aciklayici varsayilan yeterli")
            continue
        if SENSITIVE_NAME_RE.search(key.upper()) and not _is_safe_assignment(key, value):
            rep.err("ENV_EXAMPLE_SECRET", ".env.example", f"satir {n}", f"`{key}` hassas bir ad ama dolu bir deger var (deger gosterilmez); bos birak")
        if CHAT_ID_NAME_RE.search(key.upper()) and CHAT_ID_VALUE_RE.match(v):
            rep.err("CHAT_ID_VALUE", ".env.example", f"satir {n}", f"`{key}` icin gercek bir chat id var (deger gosterilmez); bos birak")


def _check_readmes(root: Path, rep: Report, allow_placeholders: bool) -> None:
    legacy = _is_legacy_layout(root)
    if legacy:
        # eski duzen: README.md Turkce, README.en.md Ingilizce
        pairs = (("README.md", README_TOPICS_TR), (LEGACY_README, README_TOPICS_EN))
    else:
        # yeni duzen: README.md Ingilizce, README.tr.md Turkce
        pairs = (("README.md", README_TOPICS_EN), ("README.tr.md", README_TOPICS_TR))
    for fn, topics in pairs:
        f = root / fn
        if not f.exists():
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        if len(text.strip()) < 200:
            rep.warn("README_THIN", fn, "", "README cok kisa")
        folded = _fold(text)
        for needle, label in topics.items():
            if needle not in folded:
                rep.warn("README_SECTION", fn, "", f"README'de `{label}` konusu gecmiyor (bkz. docs/README-STANDARD.md)")
        if README_PLACEHOLDER_RE.search(text):
            if allow_placeholders:
                rep.info("PLACEHOLDER", fn, "", "yer tutucu dolu (sablon modu)")
            else:
                rep.warn("README_PLACEHOLDER", fn, "", "README'de doldurulmamis yer tutucu (<ORNEK>) var")
    if not legacy:
        _check_lang_switch(root, rep)


def _check_lang_switch(root: Path, rep: Report) -> None:
    """README.md ve README.tr.md birbirine dil gecis baglantisi vermeli."""
    for fn, target in (("README.md", "README.tr.md"), ("README.tr.md", "README.md")):
        f = root / fn
        if not f.exists():
            continue
        head = "\n".join(f.read_text(encoding="utf-8", errors="replace").splitlines()[:40])
        if not re.search(rf"\]\(\.?/?{re.escape(target)}\)|href=[\"']\.?/?{re.escape(target)}[\"']", head):
            rep.warn("README_LANG_SWITCH", fn, "", f"dosyanin basinda `{target}` dil gecis baglantisi yok (bkz. docs/README-STANDARD.md)")


def _check_dotenv(root: Path, rep: Report) -> None:
    for fn in (".env", ".env.local", ".env.production"):
        if (root / fn).exists():
            gi = root / ".gitignore"
            ignored = gi.exists() and re.search(rf"^/?{re.escape(fn)}\s*$|^\.env\*?\s*$", gi.read_text(encoding="utf-8", errors="replace"), re.MULTILINE)
            if ignored:
                rep.warn("DOTENV_PRESENT", fn, "", f"`{fn}` yerelde var ve .gitignore'da; yayinlamadan once repoda olmadigindan emin ol")
            else:
                rep.err("DOTENV_NOT_IGNORED", fn, "", f"`{fn}` var ve .gitignore'da degil; sirlar repoya girer")


# --------------------------------------------------------------------------- secret scan

def _iter_text_files(root: Path) -> Iterable[Path]:
    for p in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        if not p.is_file() or p.is_symlink():
            continue
        try:
            if p.stat().st_size > SCAN_MAX_BYTES:
                continue
            head = p.read_bytes()[:4096]
        except OSError:
            continue
        if b"\x00" in head:
            continue
        yield p


def scan_text(text: str, label: str, rep: Report) -> None:
    for n, line in enumerate(text.splitlines(), 1):
        if IGNORE_MARK in line:
            continue
        for pname, rx, sev in SECRET_PATTERNS:
            if rx.search(line):
                rep.add(sev, "SECRET_LEAK", label, f"satir {n}", f"sir benzeri dizgi ({pname}); deger gosterilmez. Gercekse hemen iptal et ve repodan temizle")
        for m in EMAIL_RE.finditer(line):
            dom = m.group(1).lower()
            if not any(dom == d or dom.endswith("." + d) for d in SAFE_EMAIL_DOMAINS) and not dom.endswith((".invalid", ".test", ".example")):
                rep.warn("EMAIL_FOUND", label, f"satir {n}", "e-posta adresi var (deger gosterilmez); kisisel degilse `example.com` kullan")
                break
        am = re.search(r"\b([A-Z][A-Z0-9_]*CHAT_IDS?)\b[\"']?\s*[:=]\s*[\"']?(-?\d[\d,\s-]{4,})", line)
        if am and CHAT_ID_VALUE_RE.match(am.group(2).strip().strip("\"'")):
            rep.err("CHAT_ID_VALUE", label, f"satir {n}", f"`{am.group(1)}` icin gercek chat id benzeri deger var (deger gosterilmez)")


def scan_secrets(root: Path, rep: Report) -> None:
    for f in _iter_text_files(root):
        rel = str(f.relative_to(root))
        scan_text(f.read_text(encoding="utf-8", errors="replace"), rel, rep)


# --------------------------------------------------------------------------- CLI

def run(path: Path, allow_placeholders: bool = False, secret_scan: bool = True) -> Report:
    rep = Report()
    if path.is_dir():
        check_dir(path, rep, allow_placeholders, secret_scan)
    elif path.is_file():
        text = path.read_text(encoding="utf-8", errors="replace")
        doc = load_manifest(text, path.name, rep)
        if doc is not None:
            check_manifest(doc, path.name, rep, allow_placeholders)
            check_console_flow(text, doc, path.name, rep)
        if secret_scan:
            scan_text(text, path.name, rep)
    else:
        rep.err("PATH_NOT_FOUND", str(path), "", "yol yok")
    return rep


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Komuta stack yerel on dogrulayicisi (dizin veya komuta yaml dosyasi).")
    ap.add_argument("path", help="stack dizini veya tek bir .yaml/.yml manifest")
    ap.add_argument("--allow-placeholders", "--template", action="store_true", dest="allow_placeholders",
                    help="<...> yer tutuculari hata sayma (template/ ve examples/ icin)")
    ap.add_argument("--strict", action="store_true", help="uyarilar da basarisizlik sayilir")
    ap.add_argument("--format", choices=("text", "json"), default="text")
    ap.add_argument("--no-secret-scan", action="store_true", help="sir sizinti taramasini atla")
    ap.add_argument("--quiet", action="store_true", help="INFO satirlarini gizle")
    ap.add_argument("--console", action="store_true",
                    help="konsola yapistirilinca plan oncesi hangi degerlerin soruldugunu goster (komuta.yaml)")
    args = ap.parse_args(argv)

    rep = run(Path(args.path), args.allow_placeholders, not args.no_secret_scan)
    choices: list[dict[str, Any]] | None = None
    if args.console:
        p = Path(args.path)
        mf = p / "komuta.yaml" if p.is_dir() else p
        if mf.is_file():
            ctext = mf.read_text(encoding="utf-8", errors="replace")
            choices = console_choices(ctext, load_manifest(ctext, mf.name, Report()))
    errors, warnings = rep.count(ERROR), rep.count(WARNING)
    failed = errors > 0 or (args.strict and warnings > 0)

    if args.format == "json":
        print(json.dumps({"path": args.path, "errors": errors, "warnings": warnings, "ok": not failed,
                          "findings": [asdict(f) for f in rep.items],
                          **({"console_choices": choices} if choices is not None else {})}, ensure_ascii=False, indent=2))
    else:
        order = {ERROR: 0, WARNING: 1, INFO: 2}
        for f in sorted(rep.items, key=lambda x: order[x.severity]):
            if args.quiet and f.severity == INFO:
                continue
            print(f.render())
        verdict = "BASARISIZ" if failed else "GECTI"
        print(f"\n{verdict}: {errors} hata, {warnings} uyari, {rep.count(INFO)} bilgi  [{args.path}]")
        if choices is not None:
            print("\nKonsol yapistirilinca \"Plan olustur\" oncesi sorar:\n" + format_console_choices(choices))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
