# Keyglass Module Registry

> [!IMPORTANT]
> ## Keyglass is an independent project, not affiliated with or endorsed by Flux.

Zero-server static module catalog for **Keyglass Studio** (`keyglass-dev/keyglass`), modeled after Obsidian Community Plugins and Homebrew Taps.

## Submitting Your Module

1. Host your module in a public GitHub repository containing `module.toml`, `script.lua` (and/or `host/`), `LICENSE`, and `README.md`.
2. Add your links & metadata in `module.toml` (`author`, `license`, `homepage`, `repository`, `support_url`, `discord_url`, `changelog`).
3. Verify locally with `fluxctl modules validate <path>` and `fluxctl perf --watch`.
4. Open a 1-line PR adding your repo to `sources.json`:
   ```json
   { "source": "github:your-user/your-repo" }
   ```
   *(Use `"github:your-user/your-repo//subdir"` for a subdirectory inside a monorepo.)*
5. When merged, GitHub Actions runs `scripts/build-catalog.py` to publish `catalog.json` with SHA-256 hashes, permission flags, and metadata.

## Deprecating, Renaming, or Moving a Listed Module

Leave a tombstone in your old `module.toml` (then rebuild `catalog.json` or update your repo):

```toml
deprecated = true
deprecation_message = "Moved to new-org/new-repo — click Migrate to carry over your settings."
moved_to = "github:new-org/new-repo"
replaced_by = "new-module-id"
```

Keyglass Studio hides deprecated entries from default browse results and prompts existing users to review permissions and migrate with one click.

## Running Your Own Catalog (“Tap”)

Copy `sources.json`, `scripts/build-catalog.py`, and `.github/workflows/build-catalog.yml` into your own GitHub repo to host an independent `catalog.json` on GitHub Pages. Users can subscribe under **Manage Modules → Lists & Direct Install → + Add List**.

For full guidelines (including how to request a custom catalog be included by default), see [`keyglass-dev/keyglass/docs/submitting-modules-and-catalogs.md`](https://github.com/keyglass-dev/keyglass/blob/main/docs/submitting-modules-and-catalogs.md).

## License

Dual-licensed under MIT ([LICENSE-MIT](LICENSE-MIT)) or Apache-2.0 ([LICENSE-APACHE](LICENSE-APACHE)).
