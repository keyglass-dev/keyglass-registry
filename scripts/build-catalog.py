#!/usr/bin/env python3
"""Builds a static `catalog.json` (Obsidian / Homebrew-Tap style) from `sources.json`.

Zero third-party Python dependencies (works on Python 3.9+ and GitHub Actions for $0/mo).
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_PATH = ROOT / "sources.json"
OUT_PATH = ROOT / "catalog.json"


def parse_manifest_toml(text: str) -> dict:
    """Minimal TOML reader for top-level module.toml metadata + [entrypoints]."""
    out = {"entrypoints": {}}
    section = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[["):
            section = "__array__"
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            continue
        if "=" not in line:
            continue
        k, v = [p.strip() for p in line.split("=", 1)]
        if section == "__array__":
            continue
        if v.startswith('"') and v.endswith('"'):
            val = v[1:-1]
        elif v in ("true", "false"):
            val = (v == "true")
        elif v.startswith("[") and v.endswith("]"):
            val = re.findall(r'"([^"]*)"', v)
        else:
            val = v
        if section is None:
            out[k] = val
        elif section == "entrypoints":
            out["entrypoints"][k] = val
    return out


def hash_dir(d: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(d.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(d).as_posix()
        if (
            rel.startswith(".git/")
            or "/.git/" in rel
            or rel.startswith("data/")
            or "/data/" in rel
            or rel.startswith("__pycache__/")
            or "/__pycache__/" in rel
            or rel.endswith(".pyc")
            or p.name in (".DS_Store", ".keyglass-source.json")
        ):
            continue
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(p.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def resolve_source_dir(source: str, clone_cache: dict, tmp_root: Path) -> Path | None:
    if source.startswith("github:"):
        rest = source[len("github:"):]
        repo_spec, subdir = (rest.split("//", 1) + [""])[:2]
        repo_path, ref = (repo_spec.split("@", 1) + [""])[:2]
        cache_key = f"{repo_path}@{ref}"
        if cache_key not in clone_cache:
            dest = tmp_root / re.sub(r"[^A-Za-z0-9_.-]+", "_", cache_key)
            url = f"https://github.com/{repo_path}.git"
            cmd = ["git", "clone", "--depth", "1"]
            if ref:
                cmd += ["--branch", ref]
            cmd += [url, str(dest)]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            clone_cache[cache_key] = dest
        base = clone_cache[cache_key]
        target = base / subdir.strip("/") if subdir else base
        return target if target.is_dir() else None
    if "//" in source and not source.startswith(("http://", "https://")):
        base, sub = source.split("//", 1)
        p = Path(base).expanduser() / sub
        return p if p.is_dir() else None
    p = Path(source).expanduser()
    return p if p.is_dir() else None


def main():
    doc = json.loads(SOURCES_PATH.read_text(encoding="utf-8"))
    entries = []
    clone_cache: dict = {}
    tmp_root = Path(tempfile.mkdtemp(prefix="kg-registry-build-"))
    try:
      for item in doc.get("sources", []):
        src = item["source"]
        local_dir = resolve_source_dir(src, clone_cache, tmp_root)
        if local_dir is None:
            if "id" in item and "name" in item:
                entries.append(item)
            continue
        toml_path = local_dir / "module.toml"
        if not toml_path.is_file():
            print(f"WARN: skipping {src} (missing module.toml)", file=sys.stderr)
            continue
        manifest_text = toml_path.read_text(encoding="utf-8")
        if re.search(r'^\s*kind\s*=\s*"key"', manifest_text, re.MULTILINE):
            # A key's behavior must come from the user's keymap binding, so a setting that ties a
            # feature to a physical key is not listable; the module should declare [[actions]].
            print(f"ERROR: skipping {src}: a kind = \"key\" setting ties a feature to a physical key outside the keymap", file=sys.stderr)
            continue
        m = parse_manifest_toml(manifest_text)
        ep = m.get("entrypoints") or {}
        entry = {
            "id": m["id"],
            "name": m.get("name", m["id"]),
            "version": m.get("version", "1.0.0"),
            "description": m.get("description", ""),
            "author": m.get("author", "Keyglass"),
            "license": m.get("license", "MIT OR Apache-2.0"),
            "category": m.get("category", "widget"),
            "tags": m.get("tags", []),
            "host_requirement": m.get("host_requirement", "none"),
            "runs_host_process": bool(ep.get("host")),
            "slot_capable": bool(m.get("slot_capable", False)),
            "homepage": m.get("homepage") or None,
            "repository": m.get("repository") or None,
            "support_url": m.get("support_url") or None,
            "discord_url": m.get("discord_url") or None,
            "changelog": m.get("changelog") or None,
            "changelog_url": m.get("changelog_url") or None,
            "maturity": (m.get("maturity") or ("deprecated" if m.get("deprecated") else "stable")).lower(),
            "deprecated": bool(m.get("deprecated", False)) or (str(m.get("maturity", "")).lower() in ("deprecated", "abandoned")),
            "deprecation_message": m.get("deprecation_message") or None,
            "moved_to": m.get("moved_to") or None,
            "replaced_by": m.get("replaced_by") or None,
            "preview": (
                "preview.gif"
                if (local_dir / "preview.gif").is_file()
                else ("preview.png" if (local_dir / "preview.png").is_file() else None)
            ),
            "source": src,
            "sha256": hash_dir(local_dir),
        }
        entries.append(entry)
    finally:
      shutil.rmtree(tmp_root, ignore_errors=True)

    catalog = {
        "schema_version": 1,
        "id": doc.get("id", "keyglass-official"),
        "name": doc.get("name", "Keyglass Official Modules"),
        "description": doc.get("description", "Curated first-party & community modules for Keyglass"),
        "homepage": doc.get("homepage", "https://github.com/keyglass-dev/keyglass-registry"),
        "entries": sorted(entries, key=lambda e: e["name"].lower()),
    }
    OUT_PATH.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    print(f"Built {OUT_PATH} with {len(entries)} rich entries.")


if __name__ == "__main__":
    main()
