[简体中文](README.md) · English

# Slate Minimal (`community.slate`)

A cool-gray, sharp-cornered minimal dark theme for [Iris](https://github.com/Alpenl/iris), paired with Iris's **Floating** chrome style. Inspired by the Zed editor; unofficial, unaffiliated with Zed Industries, and contains no Zed code, icons, or font assets.

## What's Included

- Cool-gray dark surface palette with muted blue accents (`#74ADE8`).
- Sharp-cornered controls (`corner_radius: 0`, while avatars and status dots stay circular).
- Subtle yet visible dividers respecting Iris's host contrast guardrails.
- System UI font + `IBM Plex Mono` (bundled in Iris), with no custom icon overrides.
- Pairs with Iris's **Floating** chrome style (`preferred_chrome_style: "floating"`): when **Chrome Style** is set to **Follow Theme**, the titlebar and playback dock auto-hide during playback when the sidebar is collapsed and the pointer leaves the controls, while remaining visible in empty state or when the sidebar is open.
- Fully compatible with Iris's two-page sidebar (`Playlist / Browse` in `v0.0.29+`) using existing theme tokens (`sidebar_bg`, `window_bg`, `selected`, `hover`, `card_bg`, `line`, `scrim`, `accent`, `row_height: 24`) — no extra theme keys required.

## Notes

- Declarative shell capabilities (hidden titlebar, bottom-hover dock, sidebar app entries, divider hiding) are supported by Iris `v0.0.26+` (`Minimal` / `shell` spec); `community.slate` intentionally stays on the standard `floating` chrome preset without hiding the titlebar permanently.
- macOS outer window frame corner radius is controlled by macOS itself and cannot be overridden to square corners by a theme.

## Permissions

| Permission | Purpose |
| --- | --- |
| `ui_theme` | Register the declarative `Slate 极简` color palette, font pairing, metrics (`row_height: 24`), and `floating` chrome preference. Purely declarative (`entry: null`, no Wasm code executed). |

## Installation & Usage

1. Open **Iris → Settings → Plugins → Discover → Manual Install → GitHub Repo…** and enter `iris-plugins/iris-plugin-slate`, **or** download `community.slate.irisplugin` from **Releases** and install via **Local Package…**.
2. Confirm the single `ui_theme` permission in the review dialog.
   *(Note: the package digest shown in Iris's review dialog is computed over archive entries and differs from the outer `.irisplugin` file SHA-256 listed in `SHA256SUMS`; release notes list both.)*
3. Select **Slate 极简** in **Settings → Appearance → Theme & Fonts**, and leave **Chrome Style** on **Follow Theme** to activate the Floating layout.

## Compatibility & Verified Platforms

- **Iris version**: Protocol 2 / ABI 2, Plugin API `0.0.1` (`Iris v0.0.27+`; compatible with the two-page sidebar in `v0.0.29+`).
- **macOS**: Verified on 2026-12-06 against Iris `acc2737` (install, activation, Floating auto-hide/reveal, sidebar toggle, narrow window, 1.35× UI scale, fullscreen roundtrip, restart persistence, and Reset Appearance).
- **Windows**: Verified on 2026-12-11 against Iris `v0.0.29` (`5a7951d`, Windows x64, 175% DPI) via `scripts/plugin-ui-harness.py` (`slate-minimal` theme activation, 165/165 matrix sweep with 0 color/contrast/overlap errors, `row_height: 24` single-line list alignment, and `reset_appearance`).

## Local Packaging & Tests

Requires Python 3.10+:

```bash
python3 -B package.py --manifest-only-check
python3 -B package.py --versioned-copy
python3 -B -m unittest discover -s tests -v
```

Outputs are written to `dist/` (`community.slate.irisplugin`, `community.slate-v<version>.irisplugin`, and `SHA256SUMS`).

## License

Dual-licensed under `MIT OR Apache-2.0`.
