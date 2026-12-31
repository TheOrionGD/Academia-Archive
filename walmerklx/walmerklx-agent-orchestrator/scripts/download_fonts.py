"""
download_fonts.py — Cross-platform font downloader (no extra deps beyond stdlib).

Downloads six TTF files required by pdf_export.py into the fonts/ directory:
  Outfit-Light.ttf, Outfit-SemiBold.ttf, Outfit-Bold.ttf,
  Inter-Regular.ttf, Inter-Medium.ttf, JetBrainsMono-Regular.ttf

Run from the project root:
    python scripts/download_fonts.py
"""

import http.client
import io
import os
import urllib.parse
import zipfile

FONTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts"
)

# Direct raw TTF URLs — google-fonts GitHub mirror + JetBrains GitHub
FONT_URLS = [
    (
        "Outfit-Light.ttf",
        "https://raw.githubusercontent.com/Outfitio/Outfit-Fonts/main/fonts/ttf/Outfit-Light.ttf",
    ),
    (
        "Outfit-SemiBold.ttf",
        "https://raw.githubusercontent.com/Outfitio/Outfit-Fonts/main/fonts/ttf/Outfit-SemiBold.ttf",
    ),
    (
        "Outfit-Bold.ttf",
        "https://raw.githubusercontent.com/Outfitio/Outfit-Fonts/main/fonts/ttf/Outfit-Bold.ttf",
    ),
    (
        "JetBrainsMono-Regular.ttf",
        "https://github.com/JetBrains/JetBrainsMono/raw/master/fonts/ttf/JetBrainsMono-Regular.ttf",
    ),
]

INTER_RELEASE_URL = "https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip"
INTER_TARGETS = {
    "Inter-Regular.ttf",
    "Inter-Medium.ttf",
}


def _https_get_bytes(url: str, *, timeout: int = 60, max_redirects: int = 5) -> bytes:
    """Fetch HTTPS URL bytes strictly enforcing https:// scheme (blocks file://, ftp://, etc.)."""
    current = url
    for _ in range(max_redirects + 1):
        parsed = urllib.parse.urlsplit(current)
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError(f"Disallowed download URL scheme: '{parsed.scheme}'")
        path = parsed.path or "/"
        if parsed.query:
            path = f"{path}?{parsed.query}"
        conn = http.client.HTTPSConnection(parsed.netloc, timeout=timeout)
        try:
            conn.request("GET", path, headers={"User-Agent": "Mozilla/5.0 (compatible; font-downloader/1.0)"})
            resp = conn.getresponse()
            if resp.status in (301, 302, 303, 307, 308):
                location = resp.getheader("Location")
                if not location:
                    raise RuntimeError(f"Redirect HTTP {resp.status} without Location header for {current}")
                current = urllib.parse.urljoin(current, location)
                continue
            if resp.status >= 400:
                raise RuntimeError(f"Download failed with HTTP {resp.status} for {current}")
            return resp.read()
        finally:
            conn.close()
    raise RuntimeError(f"Too many redirects while downloading {url}")


def _download(url: str, dest: str) -> None:
    filename = os.path.basename(dest)
    print(f"  Downloading {filename}...", end=" ", flush=True)
    data = _https_get_bytes(url, timeout=60)
    with open(dest, "wb") as f:
        f.write(data)
    print(f"OK ({len(data):,} bytes)")


def _download_inter() -> None:
    print(f"  Downloading Inter fonts from release...", end=" ", flush=True)
    data = _https_get_bytes(INTER_RELEASE_URL, timeout=60)
    print(f"OK ({len(data):,} bytes)")
    
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for name in zf.namelist():
            base_name = os.path.basename(name)
            if base_name in INTER_TARGETS and name.endswith(".ttf"):
                dest = os.path.join(FONTS_DIR, base_name)
                with zf.open(name) as src_f, open(dest, "wb") as dst_f:
                    dst_f.write(src_f.read())
                print(f"  Extracted {base_name}")


def main() -> None:
    os.makedirs(FONTS_DIR, exist_ok=True)
    print(f"Fonts directory: {FONTS_DIR}\n")

    for filename, url in FONT_URLS:
        dest = os.path.join(FONTS_DIR, filename)
        if os.path.exists(dest) and os.path.getsize(dest) > 1000:
            print(f"  [skip] {filename} already present")
            continue
        _download(url, dest)

    # Check if Inter fonts are present
    missing_inter = [
        f for f in INTER_TARGETS
        if not os.path.exists(os.path.join(FONTS_DIR, f))
        or os.path.getsize(os.path.join(FONTS_DIR, f)) < 1000
    ]
    if missing_inter:
        _download_inter()
    else:
        print("  [skip] Inter fonts already present")

    print("\nAll fonts downloaded.")

    # Verify all present
    all_targets = [f for f, _ in FONT_URLS] + list(INTER_TARGETS)
    missing = [
        f for f in all_targets
        if not os.path.exists(os.path.join(FONTS_DIR, f))
        or os.path.getsize(os.path.join(FONTS_DIR, f)) < 1000
    ]
    if missing:
        print(f"\nWARNING - missing/corrupt fonts: {missing}")
        raise SystemExit(1)
    print("All 6 font files verified OK")


if __name__ == "__main__":
    main()
