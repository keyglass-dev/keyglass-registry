# Keyglass Module Registry

> [!IMPORTANT]
> ## Keyglass is an independent project, not affiliated with or endorsed by Flux.

Zero-server static module catalog for **Keyglass Studio** (`keyglass-dev/keyglass`), modeled after Obsidian Community Plugins and Homebrew Taps.

## How It Works

1. Authors host their own module in any public GitHub repo (or monorepo subdirectory) containing `module.toml`, `script.lua`, and optional `host/`.
2. To list a module here, open a 1-line PR adding its source to `sources.json`.
3. `scripts/build-catalog.py` (run automatically by GitHub Actions) compiles a single static `catalog.json` with SHA-256 hashes, permission disclosure flags, and links (`homepage`, `repository`, `support_url`, `discord_url`, `changelog`).
4. Anyone can also publish their own independent `catalog.json` (a **Module List / Tap**) and subscribe to it inside **Keyglass Studio → Manage Modules → Lists & Direct Install**.

## License

Dual-licensed under MIT ([LICENSE-MIT](LICENSE-MIT)) or Apache-2.0 ([LICENSE-APACHE](LICENSE-APACHE)).
