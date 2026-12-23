"""Copy public Cloudflare Pages files into dist."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
PAGES = ("tai-xiu-online", "nha-cai-tai-xiu", "kinh-nghiem-tai-xiu", "go88-tai-xiu", "blog", "luat-tai-xiu")


def copy_file(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)


def main():
    from blog_listing import render_blog
    render_blog()
    for name in ("index.html", "404.html", "_headers", "robots.txt", "sitemap.xml",
                 "google2bbc40a100cc3fa2.html"):
        copy_file(ROOT / name, DIST / name)
    for slug in PAGES:
        copy_file(ROOT / slug / "index.html", DIST / slug / "index.html")
    for asset in (ROOT / "assets").iterdir():
        if asset.suffix.lower() in (".webp", ".svg", ".css", ".js"):
            copy_file(asset, DIST / "assets" / asset.name)
    print(f"Public files copied to {DIST}")


if __name__ == "__main__":
    main()
