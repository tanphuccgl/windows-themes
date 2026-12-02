# Phuc Apps — Original Windows Themes

Five original Windows theme collections, each with four 3840 × 2160 wallpapers and a coordinated accent color. The artwork is made from deterministic, original procedural illustrations; no third-party photographs, logos, or borrowed theme assets are included.

These are native CAB-based `.themepack` downloads. Each package contains one Windows `.theme` configuration and four local JPEG images. There are no executables, scripts, remote downloads, permissions, accounts, analytics, paid unlocks, or trials.

## Collections

### Saigon Rainlight

Teal night-city studies: river skyline, elevated bridge, rain-lit street, and cable bridge.

![Four Saigon Rainlight wallpapers](saigon-rainlight/previews/saigon-rainlight-contact-sheet.jpg)

[Download Saigon Rainlight](https://github.com/tanphuccgl/windows-themes/releases/download/v1.0.0/saigon-rainlight-1.0.0.themepack)

### Lotus Paper Garden

Ivory paper and sage botanical linework, with four distinct lotus compositions.

![Four Lotus Paper Garden wallpapers](lotus-paper-garden/previews/lotus-paper-garden-contact-sheet.jpg)

[Download Lotus Paper Garden](https://github.com/tanphuccgl/windows-themes/releases/download/v1.0.0/lotus-paper-garden-1.0.0.themepack)

### Indigo Orbit Lines

Indigo orbital studies, subtle stars, planetary rings, and geometric constellations.

![Four Indigo Orbit Lines wallpapers](indigo-orbit-lines/previews/indigo-orbit-lines-contact-sheet.jpg)

[Download Indigo Orbit Lines](https://github.com/tanphuccgl/windows-themes/releases/download/v1.0.0/indigo-orbit-lines-1.0.0.themepack)

### Terracotta Horizon

Warm layered dunes, a desert arch, flowing sand, and mesa silhouettes.

![Four Terracotta Horizon wallpapers](terracotta-horizon/previews/terracotta-horizon-contact-sheet.jpg)

[Download Terracotta Horizon](https://github.com/tanphuccgl/windows-themes/releases/download/v1.0.0/terracotta-horizon-1.0.0.themepack)

### Jade Bamboo Mist

Forest-green bamboo, layered mountain mist, moonlit stems, and a quiet valley.

![Four Jade Bamboo Mist wallpapers](jade-bamboo-mist/previews/jade-bamboo-mist-contact-sheet.jpg)

[Download Jade Bamboo Mist](https://github.com/tanphuccgl/windows-themes/releases/download/v1.0.0/jade-bamboo-mist-1.0.0.themepack)

## Install and switch

Download a `.themepack` and open it on Windows to import and apply the theme. Windows Settings → Personalization → Themes lets you switch to another theme or restore your previous one. Pictures use Fill positioning, so their edges may be cropped on displays with a different aspect ratio. Slideshow interval is 30 minutes. Windows controls activation, personalization restrictions, and supported display behavior.

## Build and provenance

`catalog.json` lists the twenty original wallpaper files, their dimensions and SHA-256 hashes. `tools/art.py` regenerates the illustrations. `tools/package_themes.py` writes the actual Windows CAB container and validates all extracted image bytes. Install the pinned dependencies in `requirements.txt` in a local Python virtual environment before running these tools. Package checksums are in `checksums.sha256`.

## Distribution status

This repository is the creator's portfolio and direct-download collection. It is not a Microsoft Store listing or a claim of Microsoft certification or endorsement. The Microsoft Store Theme Contributor Interest program has a separate selection process. The creator also publishes the corresponding five approved static Firefox themes as Phuc Apps.

Copyright 2026 Phuc Apps. See [LICENSE](LICENSE) for personal-use permission and artwork rights.
