# Platform specifications

These rules back `scripts/render.py` and `assets/template.html`. Update this file alongside the renderer when X or LinkedIn change feed geometry, or when adding a dedicated renderer for a newly connected Buffer channel.

## X (Twitter)

### Feed geometry and typography

| Setting | Desktop | Mobile |
|---|---|---|
| Feed card width | 598 px | 375 px |
| Text column width | 518 px (40 px avatar + 10 px gap + 32 px padding) | 295 px |
| Body font | 15 px / 20 px line-height, system sans | 15 px / 20 px |
| Authentic themes | Lights Out (`#000000`), Dim (`#15202b`), Light (`#ffffff`) | Same |

### Weighted character counting (`twitter-text` v3)

- **Standard Latin, accents, numbers, punctuation, spaces, and newlines:** 1 character each.
- **URLs:** 23 characters each (`t.co` wrapping), regardless of raw URL length.
- **Emojis (including ZWJ sequences, skin-tone modifiers, keycaps, and flags):** 2 characters per grapheme cluster.
- **Wide Unicode and CJK outside weight-1 ranges (`U+0000..10FF`, `U+2000..200D`, `U+2010..201F`, `U+2032..2037`):** 2 characters each.
- **Attached media (images, GIFs, videos):** 0 characters.

### Limits and truncation

- **X Free (`tier: "free"`):** hard cap at 280 weighted characters. Characters past 280 cannot be posted in one tweet and highlight in red (`#f4212e` tint).
- **X Premium (`tier: "premium"` or toolbar toggle):** up to 25,000 weighted characters; timeline folds near 280 weighted characters or 6 lines with an inline blue `Show more` toggle.
- **Threads:** tweets link vertically through a 2 px connector line under each avatar; each tweet is counted independently against 280.

### Media and link cards

- **1 image:** natural aspect ratio, clamped to max-height 510 px desktop / 360 px mobile.
- **2 images:** two side-by-side 7:8 tiles.
- **3 images:** one 7:8 tile on the left, two stacked 7:4 tiles on the right.
- **4 images:** 2x2 grid of 7:4 tiles.
- **Link preview card:** rendered only when no image or video is attached. Uses `summary_large_image` (1.91:1 image with bottom-left dark title pill and `From <domain>` below), falling back to a compact card without an OG image.

## LinkedIn

### Feed geometry and typography

| Setting | Desktop | Mobile |
|---|---|---|
| Feed card width | 555 px (centered inside full-width `#f4f2ee` / `#000000` feed backdrop) | 375 px |
| Text column width | 521 px | 341 px |
| Body font | 14 px / 20 px line-height, system sans | 14 px / 20 px |
| Authentic themes | Light (`#ffffff` on `#f4f2ee`), Dark (`#1b1f23` on `#000000`) | Same |

### Limits and `…more` fold rules

- **Hard cap:** 3,000 characters (spaces, emojis, and newlines count).
- **Link shortening:** on publish, URLs longer than 26 characters become `https://lnkd.in/…` links. The preview shows `https://lnkd.in/xxxxxxxx` because the hash only exists after posting, and measures the fold on that text. The character count stays on the original. The 26-character threshold comes from third-party sources ([Bitly](https://support.bitly.com/hc/en-us/articles/4407004390029-Why-does-LinkedIn-change-my-short-links), [Rebrandly](https://www.rebrandly.com/blog/linkedin-url-shortener)), not from LinkedIn's documentation.
- **Visual line fold:** LinkedIn clamps by rendered visual lines at the active column width, and every blank line counts as a full 20 px line:

| Attachment state | Desktop fold | Mobile fold |
|---|---|---|
| Text-only post | 5 lines (~210–240 chars dense) | 3 lines (~140–160 chars dense) |
| Post with image, PDF carousel, or link card | 3 lines (~140–180 chars dense) | 2 lines (~90–120 chars dense) |

- **Fold measurement:** `assets/template.html` measures real wrapped height in a hidden clone matching the active column width and font metrics, reserving space for `…more` on the final visible line so toggling Desktop and Mobile updates the cutoff live.

### Media, carousels, and link cards

- **Images:** 1 full-bleed image, 2 side-by-side 4:5 tiles, 3 (one 16:9 top + two 4:3 bottom), 4 (2x2 of 4:3), and 5+ with a `+N` dark overlay on tile 4.
- **PDF carousels:** local `.pdf` files convert to PNG slides via `pdftoppm -png -r 140`, rendered in LinkedIn's dark document bar (`#38434f`) with slide counter, previous/next buttons, and progress bar.
- **Link preview card:** rendered only when no image or PDF carousel is attached.

## Generic fallback channels

Any Buffer channel without a dedicated renderer (such as Bluesky, Threads, Mastodon, or Instagram) renders in a clean neutral card using `charLimit` defaults (`bluesky`: 300, `threads`: 500, `mastodon`: 500, `instagram`: 2200) and displays a note indicating no platform-specific chrome exists yet.
