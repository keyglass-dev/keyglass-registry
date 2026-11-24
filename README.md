# KeyGlass Module Registry

Zero-server static module catalog for **KeyGlass** (Obsidian / Homebrew Tap pattern).
- Add a module by adding its repo URL to `sources.json`.
- `scripts/build-catalog.py` compiles a single static `catalog.json` with SHA-256 content hashes and permission metadata.
- Subscribe to this registry (or any third-party Tap!) inside **KeyGlass → Manage Modules → Module Lists**.
