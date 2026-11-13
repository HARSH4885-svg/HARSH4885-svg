# Redesign V2 Project Notes

## Deferred Requirements

### 1. All-Time GitHub Statistics (Phase 9 / Stage 5)
- User change of preference: Do NOT restrict GitHub stats to the current year (2026).
- Use **all-time statistics** across all supported metrics (total commits, repositories, stars, pull requests, etc.).
- Update data collection scripts (`scripts/github-stats/update_stats.py`) and SVG template (`generated/terminal-stats.svg`) accordingly when reaching this section.

### 2. Name in Contribution Snake (Phase 10 / Stage 5)
- Incorporate the name **HARSHVARDHAN** into the contribution snake / contribution graph design.
- Make it visually appealing and integrate seamlessly with the actual contribution animation.
- Handle in both dark and light themes.

---

## Approved Design Decisions

- **Name Typography:** Exact spelling `Harshvardhan`, natural tracking, single word.
- **Color Palette:**
  - Dark: `#0A0A0A` (Deep Black), `#141414` (Charcoal), `#EDE8DC` (Ivory), `#B49A62` (Muted Gold accent).
  - Light: `#FAF8F3` (Warm Ivory), `#1A1D20` (Dark Charcoal), `#C4B9A5` (Tournament Sand), `#8A6D2F` (Antique Gold accent).
- **Chess Pieces:** Authentic Staunton tournament vector silhouettes.
- **Theme Switching:** Dual theme support via `<picture>` with `(prefers-color-scheme: dark)` and `(prefers-color-scheme: light)`.
