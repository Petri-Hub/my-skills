#!/usr/bin/env python3
"""Render high-fidelity social media feed previews (X, LinkedIn, fallback) to HTML.

Usage:
  python3 render.py <input.json | -> [--out <output.html>] [--no-og] [--text-preview]

Input JSON is documented in ../references/schema.md.
Text is preserved verbatim; this script never alters post wording.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import io
import json
import mimetypes
import re
import subprocess
import sys
import tempfile
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from PIL import Image

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

SKILL_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = SKILL_DIR / "assets"
TEMPLATE_PATH = ASSETS_DIR / "template.html"
PROFILES_PATH = ASSETS_DIR / "profiles.json"
DEFAULT_ARCHIVE_DIR = Path.home() / "Desktop" / "Temporary" / "post-previews"

PLATFORM_ALIASES = {
    "x": "twitter",
    "twitter": "twitter",
    "linkedin": "linkedin",
    "li": "linkedin",
}

GENERIC_LIMITS = {
    "bluesky": 300,
    "threads": 500,
    "mastodon": 500,
    "instagram": 2200,
    "facebook": 63206,
    "tiktok": 2200,
    "youtube": 5000,
}

URL_RE = re.compile(
    r"(https?://[^\s<>()]+|"
    r"(?<![\w/])(?:[\w-]+\.)+(?:com|org|net|io|dev|ai|app|co|me|br|gov|edu|gg|tv|so|sh|xyz|tech|ly|be)(?:/[^\s<>()]*)?)",
    re.IGNORECASE,
)

# Official twitter-text v3 weight-1 ranges (outside these => weight 2)
X_WEIGHT1_RANGES = (
    (0x0000, 0x10FF),
    (0x2000, 0x200D),
    (0x2010, 0x201F),
    (0x2032, 0x2037),
)


def _is_emoji_start(cp: int) -> bool:
    return (
        0x1F300 <= cp <= 0x1FAFF
        or 0x2600 <= cp <= 0x27BF
        or 0x2300 <= cp <= 0x23FF
        or 0x1F1E6 <= cp <= 0x1F1FF
    )


def _is_skin_tone(cp: int) -> bool:
    return 0x1F3FB <= cp <= 0x1F3FF


def _char_weight_x(cp: int) -> int:
    for lo, hi in X_WEIGHT1_RANGES:
        if lo <= cp <= hi:
            return 1
    return 2


def iter_x_units(text: str):
    """Yield (start_idx, end_idx, weight, is_url) tokens using twitter-text v3 rules."""
    url_spans = [(m.start(), m.end()) for m in URL_RE.finditer(text)]
    url_idx = 0
    i = 0
    n = len(text)
    while i < n:
        if url_idx < len(url_spans) and i == url_spans[url_idx][0]:
            s, e = url_spans[url_idx]
            url_idx += 1
            yield (s, e, 23, True)
            i = e
            continue

        cp = ord(text[i])
        # Regional indicator flag pair
        if 0x1F1E6 <= cp <= 0x1F1FF and i + 1 < n and 0x1F1E6 <= ord(text[i + 1]) <= 0x1F1FF:
            yield (i, i + 2, 2, False)
            i += 2
            continue

        # Keycap sequence: [0-9#*] + optional FE0F + 20E3
        if text[i] in "0123456789#*" and i + 1 < n:
            if ord(text[i + 1]) == 0x20E3:
                yield (i, i + 2, 2, False)
                i += 2
                continue
            if ord(text[i + 1]) == 0xFE0F and i + 2 < n and ord(text[i + 2]) == 0x20E3:
                yield (i, i + 3, 2, False)
                i += 3
                continue

        # Emoji + modifiers + ZWJ chains
        if _is_emoji_start(cp):
            j = i + 1
            while j < n:
                ncp = ord(text[j])
                if ncp in (0xFE0E, 0xFE0F) or _is_skin_tone(ncp):
                    j += 1
                elif ncp == 0x200D and j + 1 < n:
                    j += 2  # consume ZWJ + joined emoji
                else:
                    break
            yield (i, j, 2, False)
            i = j
            continue

        # Combining mark attaches to previous character with 0 extra weight in NFC
        if unicodedata.category(text[i]) in ("Mn", "Me"):
            yield (i, i + 1, 0, False)
            i += 1
            continue

        yield (i, i + 1, _char_weight_x(cp), False)
        i += 1


def analyze_x_text(text: str) -> dict[str, Any]:
    weighted = 0
    url_count = 0
    overflow_index = None
    premium_fold_index = None

    for start, end, weight, is_url in iter_x_units(text):
        if is_url:
            url_count += 1
        prev = weighted
        weighted += weight
        if overflow_index is None and weighted > 280:
            overflow_index = start
            premium_fold_index = start
        elif premium_fold_index is None and prev <= 280 and weighted == 280:
            premium_fold_index = end

    return {
        "raw": len(text),
        "weighted": weighted,
        "urlCount": url_count,
        "overflowIndex": overflow_index,
        "premiumFoldIndex": premium_fold_index,
    }


def extract_first_url(text: str) -> str | None:
    m = URL_RE.search(text or "")
    if not m:
        return None
    raw = m.group(0).rstrip(".,;:!?)")
    if not re.match(r"^https?://", raw, re.IGNORECASE):
        raw = "https://" + raw
    return raw


def encode_image_data_uri(path: Path, max_dim: int = 1200, quality: int = 84) -> tuple[str, tuple[int, int]]:
    with Image.open(path) as img:
        orig_size = img.size
        has_alpha = img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)
        w, h = img.size
        if max(w, h) > max_dim:
            ratio = max_dim / float(max(w, h))
            img = img.resize((max(1, int(w * ratio)), max(1, int(h * ratio))), Image.LANCZOS)
        buf = io.BytesIO()
        if has_alpha:
            img.convert("RGBA").save(buf, format="PNG", optimize=True)
            mime = "image/png"
        else:
            img.convert("RGB").save(buf, format="JPEG", quality=quality, optimize=True)
            mime = "image/jpeg"
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:{mime};base64,{b64}", orig_size


def resolve_avatar(value: str | None) -> str:
    if not value:
        return ""
    if value.startswith(("http://", "https://", "data:")):
        return value
    candidate = Path(value).expanduser()
    if not candidate.is_absolute():
        candidate = SKILL_DIR / value
    if candidate.is_file():
        uri, _ = encode_image_data_uri(candidate, max_dim=128, quality=88)
        return uri
    return ""


def process_images(raw_images: list[Any], platform: str) -> tuple[list[dict[str, Any]], list[str]]:
    out = []
    warnings = []
    for item in raw_images or []:
        if isinstance(item, str):
            item = {"path": item}
        src = item.get("url") or item.get("src") or ""
        alt = item.get("alt") or ""
        local = item.get("path")
        if local:
            p = Path(local).expanduser()
            if p.is_file():
                src, (w, h) = encode_image_data_uri(p, max_dim=1200)
                ratio = w / max(h, 1)
                if platform == "twitter" and len(raw_images) == 1 and (ratio < 0.65 or ratio > 2.2):
                    warnings.append(f"Image ratio {w}x{h} may crop in X feed")
                elif platform == "linkedin" and len(raw_images) == 1 and ratio < 0.65:
                    warnings.append(f"Tall image {w}x{h} may crop on LinkedIn")
            else:
                warnings.append(f"Missing image: {local}")
                continue
        if src:
            out.append({"src": src, "alt": alt})
    return out, warnings


def process_carousel(carousel: dict[str, Any] | None) -> tuple[dict[str, Any] | None, list[str]]:
    if not carousel:
        return None, []
    warnings = []
    slides: list[dict[str, str]] = []
    title = carousel.get("title") or ""

    if carousel.get("pdf"):
        pdf_path = Path(carousel["pdf"]).expanduser()
        if not pdf_path.is_file():
            return None, [f"Missing PDF: {carousel['pdf']}"]
        if not title:
            title = pdf_path.stem.replace("-", " ").replace("_", " ")
        with tempfile.TemporaryDirectory(prefix="pp-pdf-") as tmp:
            prefix = str(Path(tmp) / "slide")
            proc = subprocess.run(
                ["pdftoppm", "-png", "-r", "140", str(pdf_path), prefix],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0:
                return None, [f"PDF render failed: {proc.stderr.strip() or 'pdftoppm error'}"]
            for img_path in sorted(Path(tmp).glob("slide-*.png")):
                uri, _ = encode_image_data_uri(img_path, max_dim=1080, quality=82)
                slides.append({"src": uri})
    elif carousel.get("slides"):
        for s in carousel["slides"]:
            if isinstance(s, str):
                p = Path(s).expanduser()
                if p.is_file():
                    uri, _ = encode_image_data_uri(p, max_dim=1080, quality=82)
                    slides.append({"src": uri})
                elif s.startswith(("http://", "https://", "data:")):
                    slides.append({"src": s})
            elif isinstance(s, dict):
                src = s.get("src") or s.get("url") or ""
                if s.get("path"):
                    p = Path(s["path"]).expanduser()
                    if p.is_file():
                        src, _ = encode_image_data_uri(p, max_dim=1080, quality=82)
                if src:
                    slides.append({"src": src})

    if not slides:
        return None, warnings
    return {"title": title or "Document", "slides": slides}, warnings


def fetch_og_metadata(url: str, timeout: float = 3.0) -> dict[str, Any]:
    parsed = urllib.parse.urlparse(url)
    domain = (parsed.netloc or "").removeprefix("www.")
    fallback = {"url": url, "domain": domain, "title": domain, "description": "", "image": ""}
    if BeautifulSoup is None:
        return fallback
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; PostPreview/1.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            ctype = resp.headers.get("Content-Type", "")
            if "html" not in ctype.lower():
                return fallback
            raw = resp.read(256 * 1024)
    except Exception:
        return fallback

    soup = BeautifulSoup(raw, "html.parser")

    def meta(prop: str, attr: str = "property") -> str:
        tag = soup.find("meta", attrs={attr: prop})
        if tag and tag.get("content"):
            return str(tag["content"]).strip()
        return ""

    title = meta("og:title") or meta("twitter:title", "name") or (soup.title.string.strip() if soup.title and soup.title.string else "") or domain
    desc = meta("og:description") or meta("twitter:description", "name") or meta("description", "name")
    image = meta("og:image") or meta("twitter:image", "name")
    if image:
        image = urllib.parse.urljoin(url, image)
    return {"url": url, "domain": domain, "title": title, "description": desc, "image": image}


def build_link_card(raw_link: Any, text: str, fetch_og: bool) -> dict[str, Any] | None:
    if raw_link is False:
        return None
    if isinstance(raw_link, dict):
        url = raw_link.get("url") or ""
        parsed = urllib.parse.urlparse(url)
        domain = raw_link.get("domain") or (parsed.netloc or "").removeprefix("www.")
        img = raw_link.get("image") or ""
        if img and not img.startswith(("http://", "https://", "data:")):
            p = Path(img).expanduser()
            if p.is_file():
                img, _ = encode_image_data_uri(p, max_dim=1200)
        if not raw_link.get("title") and url and fetch_og:
            og = fetch_og_metadata(url)
            return {
                "url": url,
                "domain": domain or og["domain"],
                "title": raw_link.get("title") or og["title"],
                "description": raw_link.get("description") or og["description"],
                "image": img or og["image"],
            }
        return {
            "url": url,
            "domain": domain,
            "title": raw_link.get("title") or domain,
            "description": raw_link.get("description") or "",
            "image": img,
        }
    url = raw_link if isinstance(raw_link, str) else extract_first_url(text)
    if not url:
        return None
    if fetch_og:
        return fetch_og_metadata(url)
    domain = (urllib.parse.urlparse(url).netloc or "").removeprefix("www.")
    return {"url": url, "domain": domain, "title": domain, "description": "", "image": ""}


def load_profiles() -> dict[str, Any]:
    if PROFILES_PATH.is_file():
        return json.loads(PROFILES_PATH.read_text(encoding="utf-8"))
    return {}


def merge_profile(platform: str, base_profiles: dict[str, Any], payload_profiles: dict[str, Any], post_profile: dict[str, Any] | None) -> dict[str, Any]:
    merged: dict[str, Any] = {}
    for src in (payload_profiles.get(platform), base_profiles.get(platform), post_profile):
        if isinstance(src, dict):
            for k, v in src.items():
                if v is not None and v != "":
                    merged[k] = v
    merged["avatar"] = resolve_avatar(merged.get("avatar"))
    return merged


def normalize_post(raw: dict[str, Any], idx: int, base_profiles: dict[str, Any], payload_profiles: dict[str, Any], fetch_og: bool) -> dict[str, Any]:
    plat_raw = (raw.get("platform") or raw.get("service") or "linkedin").strip().lower()
    platform = PLATFORM_ALIASES.get(plat_raw, plat_raw)
    profile = merge_profile(platform, base_profiles, payload_profiles, raw.get("profile"))

    if platform == "twitter":
        raw_items = raw.get("items") or [{"text": raw.get("text", ""), "images": raw.get("images"), "link": raw.get("link")}]
        items = []
        for item in raw_items:
            if isinstance(item, str):
                item = {"text": item}
            text = item.get("text") or ""
            metrics = analyze_x_text(text)
            images, img_warn = process_images(item.get("images") or [], "twitter")
            has_url = bool(item.get("link")) or bool(extract_first_url(text))
            link_card = None if images else build_link_card(item.get("link"), text, fetch_og)
            warnings = list(img_warn)
            tags = re.findall(r"#[\w]+", text)
            if len(tags) > 3:
                warnings.append(f"{len(tags)} hashtags (X works best with 0-2)")
            items.append({
                "text": text,
                "metrics": metrics,
                "images": images,
                "linkCard": link_card,
                "linkCardSuppressed": bool(images and has_url),
                "warnings": warnings,
            })
        label = raw.get("label") or (f"X · Thread ({len(items)})" if len(items) > 1 else "X")
        return {
            "platform": "twitter",
            "label": label,
            "timestamp": raw.get("timestamp") or "Just now",
            "profile": profile,
            "items": items,
        }

    if platform == "linkedin":
        text = raw.get("text") or ""
        images, img_warn = process_images(raw.get("images") or [], "linkedin")
        carousel, car_warn = process_carousel(raw.get("carousel"))
        has_media = bool(images or carousel)
        has_url = bool(raw.get("link")) or bool(extract_first_url(text))
        link_card = None if has_media else build_link_card(raw.get("link"), text, fetch_og)
        warnings = list(img_warn) + list(car_warn)
        tags = re.findall(r"#[\w]+", text)
        if len(tags) > 5:
            warnings.append(f"{len(tags)} hashtags (LinkedIn suggests 3-5)")
        label = raw.get("label") or ("LinkedIn · Carousel" if carousel else "LinkedIn")
        return {
            "platform": "linkedin",
            "label": label,
            "timestamp": raw.get("timestamp") or "Just now",
            "profile": profile,
            "text": text,
            "images": images,
            "carousel": carousel,
            "linkCard": link_card,
            "linkCardSuppressed": bool(has_media and has_url),
            "warnings": warnings,
        }

    # Generic fallback for any future Buffer channel
    text = raw.get("text") or ""
    images, img_warn = process_images(raw.get("images") or [], platform)
    label = raw.get("label") or platform.capitalize()
    return {
        "platform": platform,
        "label": label,
        "timestamp": raw.get("timestamp") or "Just now",
        "profile": profile,
        "text": text,
        "images": images,
        "charLimit": raw.get("charLimit") or GENERIC_LIMITS.get(platform, 500),
        "warnings": img_warn,
    }


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "preview").lower()).strip("-")
    return (s[:40] or "preview").strip("-")


def format_text_preview(data: dict[str, Any], out_path: Path) -> str:
    """Compact plain-terminal fold preview for non-T3 harnesses."""
    lines = [f"HTML preview: {out_path}"]
    for post in data["posts"]:
        plat = post["platform"]
        lines.append("")
        lines.append(f"=== {post['label']} ({plat}) ===")
        if plat == "twitter":
            for i, item in enumerate(post["items"], 1):
                m = item["metrics"]
                tag = f"[{i}/{len(post['items'])}] " if len(post["items"]) > 1 else ""
                status = f"{m['weighted']}/280" + (f" OVER +{m['weighted'] - 280}" if m["weighted"] > 280 else "")
                lines.append(f"{tag}{status}")
                text = item["text"]
                if m["overflowIndex"] is not None:
                    lines.append(text[: m["overflowIndex"]] + " <<<[280 LIMIT]>>> " + text[m["overflowIndex"] :])
                else:
                    lines.append(text)
        elif plat == "linkedin":
            text = post["text"]
            has_media = bool(post.get("images") or post.get("carousel") or post.get("linkCard"))
            d_lines = 3 if has_media else 5
            m_lines = 2 if has_media else 3
            lines.append(f"{len(text)}/3000 chars | desktop fold: line {d_lines} | mobile fold: line {m_lines}")
            # LinkedIn rewrites URLs longer than 26 characters to lnkd.in on publish.
            shown = re.sub(r"https?://[^\s<>()]+", lambda u: "https://lnkd.in/xxxxxxxx" if len(u[0]) > 26 else u[0], text)
            raw_lines = shown.splitlines()
            for idx, ln in enumerate(raw_lines, 1):
                lines.append(ln)
                if idx == m_lines and idx < len(raw_lines):
                    lines.append("  --- [mobile ...more fold] ---")
                if idx == d_lines and idx < len(raw_lines):
                    lines.append("  --- [desktop ...more fold] ---")
        else:
            lines.append(f"{len(post.get('text', ''))}/{post.get('charLimit', 500)} chars")
            lines.append(post.get("text", ""))
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Render social post previews to HTML.")
    ap.add_argument("input", help="Path to JSON payload, or '-' for stdin")
    ap.add_argument("--out", help="Output HTML path (defaults to ~/Desktop/Temporary/post-previews/<date>-<slug>.html)")
    ap.add_argument("--no-og", action="store_true", help="Skip fetching Open Graph metadata for URLs")
    ap.add_argument("--text-preview", action="store_true", help="Print plain-terminal fold preview to stdout")
    args = ap.parse_args()

    raw_json = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
    payload = json.loads(raw_json)
    raw_posts = payload.get("posts") if isinstance(payload, dict) else payload
    if not isinstance(raw_posts, list) or not raw_posts:
        print("Error: input JSON must contain a non-empty 'posts' array.", file=sys.stderr)
        return 1

    base_profiles = load_profiles()
    payload_profiles = payload.get("profiles") if isinstance(payload, dict) else {}
    if not isinstance(payload_profiles, dict):
        payload_profiles = {}

    posts = [
        normalize_post(p, i, base_profiles, payload_profiles, fetch_og=not args.no_og)
        for i, p in enumerate(raw_posts)
    ]

    render_data = {
        "posts": posts,
        "defaultStacked": bool(payload.get("stacked")) if isinstance(payload, dict) else False,
    }

    if args.out:
        out_path = Path(args.out).expanduser()
    else:
        DEFAULT_ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
        today = dt.datetime.now().strftime("%Y-%m-%d-%H%M%S")
        slug_src = payload.get("slug") if isinstance(payload, dict) else None
        if not slug_src:
            slug_src = "-".join(p["platform"] for p in posts[:3])
        out_path = DEFAULT_ARCHIVE_DIR / f"{today}-{slugify(slug_src)}.html"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    serialized = json.dumps(render_data, ensure_ascii=False)
    serialized = serialized.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    html = template.replace("/*__POST_PREVIEW_DATA__*/{}", serialized, 1)
    out_path.write_text(html, encoding="utf-8")

    if args.text_preview:
        print(format_text_preview(render_data, out_path))
    else:
        print(str(out_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
