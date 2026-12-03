# Papa Panda — brand kit

A geometric panda: bold ink outline, alert eyes looking up-and-forward, on a bamboo-lime tile.
Minimal enough to read at 16 px, with the same energy as the website.

## Colours

| Name  | Hex       | Use                               |
|-------|-----------|-----------------------------------|
| Ink   | `#111111` | Text, outlines, dark backgrounds  |
| Paper | `#f2eee6` | Light backgrounds, panda face     |
| Lime  | `#c8f03c` | Brand accent, icon tile           |
| Blue  | `#2b2bff` | Secondary accent (bursts)         |
| Orange| `#ff5b1f` | Secondary accent (bursts)         |

Type: **Anton** (headlines, wordmark), **Space Grotesk** (body), **JetBrains Mono** (labels).

## Files

| File | Use |
|------|-----|
| `papa-panda-icon.svg` | Primary icon — lime tile. App icon, favicon. |
| `papa-panda-icon-dark.svg` | Icon on ink — formal / dark contexts. |
| `papa-panda-mark.svg` | Mark only, transparent background. |
| `papa-panda-logo.svg` / `.png` | Horizontal logo for light backgrounds. |
| `papa-panda-logo-light.svg` / `.png` | Horizontal logo for dark backgrounds. |
| `og-image.png` | 1200×630 link preview (website, WhatsApp, LinkedIn, Facebook shares). |
| `social/profile-picture-lime-1024.png` | **LinkedIn & Facebook profile picture** (recommended). |
| `social/profile-picture-dark-1024.png` | Alternative profile picture. |
| `social/linkedin-cover-1128x191.png` | LinkedIn company page cover (use the `@2x` file for extra sharpness). |
| `social/facebook-cover-1640x856.png` | Facebook page cover (key content sits in the desktop 820×312 crop). |

## Rules

- Keep clear space around the logo of at least the width of one ear.
- Don't recolour the panda's face, stretch the mark, or put the lime tile on a lime background.
- Minimum size: icon 16 px, horizontal logo 24 px tall.

## Regenerate

```bash
pip install fonttools brotli
python tools/brand_gen.py .
```

Then export PNGs with `rsvg-convert` (e.g. `rsvg-convert -w 1024 -h 1024 social/avatar-lime.svg -o social/profile-picture-lime-1024.png`).
