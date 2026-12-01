# Comix for Mihon

A personal Mihon extension repo for [comix.to](https://comix.to), built and published by GitHub Actions.

## Add to Mihon

**More → Settings → Browse → Extension repos → Add**, then paste:

```
https://raw.githubusercontent.com/danielbragge/comix-mihon/repo/index.min.json
```

Then go to **Browse → Extensions** and install **Comix**. Mihon will ask you to trust the repo's signing key the first time.

Requires Mihon 0.20.1 or newer.

If the site shows a Cloudflare check, the extension opens it in an overlay for you to complete. Opening the source in WebView (globe icon) also works.

## How it works

- `src/en/comix/` is the extension source.
- Every push to `main` runs `.github/workflows/build.yml`. It builds and signs the APK, then publishes it to the `repo` branch, which is what Mihon reads.
- You can also rebuild by hand: **Actions → Build and publish → Run workflow**.

## Credits

Based on the Comix extension and build tooling from [keiyoushi/extensions-source](https://github.com/keiyoushi/extensions-source), licensed under Apache-2.0 (see `LICENSE`). This repo is not affiliated with Keiyoushi, Mihon or comix.to.
