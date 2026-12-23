"""Render blog navigation from published blog articles."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import re

ROOT = Path(__file__).resolve().parent
BLOG_POSTS = ("luat-tai-xiu",)


class ArticleInfo(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = self.date = self.image = self.alt = ""
        self.in_title = self.in_article = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "article":
            self.in_article = True
        if self.in_article and tag == "h1":
            self.in_title = True
        if self.in_article and tag == "time":
            self.date = a.get("datetime", "")
        if self.in_article and tag == "img" and not self.image:
            self.image = "/assets/" + Path(a.get("src", "")).name
            self.alt = a.get("alt", "")

    def handle_endtag(self, tag):
        if tag == "h1":
            self.in_title = False
        if tag == "article":
            self.in_article = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def render_blog():
    posts = []
    for slug in BLOG_POSTS:
        info = ArticleInfo()
        info.feed((ROOT / slug / "index.html").read_text())
        if info.title and info.date:
            posts.append((info.date, slug, info))
    posts.sort(key=lambda p: p[0], reverse=True)

    def image(info, asset_prefix="/assets/"):
        return (f'<img src="{escape(asset_prefix + Path(info.image).name)}" alt="" width="96" height="64" loading="lazy">'
                if info.image else "")

    def cover(info, prefix):
        if not info.image:
            return ""
        return (f'<img src="{escape(prefix + Path(info.image).name)}" alt="{escape(info.alt or info.title)}" '
                'width="800" height="400" loading="eager" decoding="async">')

    def date_label(date):
        return "/".join(reversed(date.split("-")))

    cards = []
    for date, slug, info in posts:
        cards.append(f'<article class="blog-card"><a class="blog-card-image" href="/{slug}/" aria-label="{escape(info.title)}">{cover(info, "assets/")}</a>'
                     f'<div class="blog-card-body"><h3><a href="/{slug}/">{escape(info.title)}</a></h3>'
                     f'<time datetime="{date}">Ngày đăng: {date_label(date)}</time></div></article>')
    main = ('<main class="content blog-content"><nav class="breadcrumbs" aria-label="Breadcrumb">'
            '<a href="/">GO88 Tài Xỉu Lab</a><span aria-hidden="true">›</span><span aria-current="page">Blog</span></nav>'
            '<section class="blog-section"><h1>Blog</h1><div class="blog-grid">'
            + ''.join(cards) + '</div></section></main>')
    for file in (ROOT / "blog.html", ROOT / "blog/index.html"):
        text = file.read_text()
        text = re.sub(r'<main class="content[^"]*">.*?</main>', lambda _: main.replace('src="assets/', 'src="../assets/') if file.name == "index.html" else main, text, count=1, flags=re.S)
        file.write_text(text)

    recent = posts[:10]
    def make_sidebar(asset_prefix):
        items = ''.join(f'<li><a href="/{slug}/">{image(info, asset_prefix)}<span>{escape(info.title)}</span></a></li>'
                    for date, slug, info in recent[:10])
        return ('<aside class="blog-latest" aria-labelledby="latest-title"><h2 id="latest-title">Bài viết mới</h2>'
               f'<ul>{items}</ul></aside>')
    for _, slug, _ in posts:
        for file in (ROOT / f"{slug}.html", ROOT / slug / "index.html"):
            sidebar = make_sidebar('../assets/' if file.name == 'index.html' else 'assets/')
            text = file.read_text()
            text = re.sub(r'(<nav class="breadcrumbs"[^>]*>.*?)(</nav>)',
                          lambda m: re.sub(r'<a href="/tai-xiu-online/">Tài Xỉu Online</a>',
                                           '<a href="/blog/">Blog</a>', m.group(1)) + m.group(2),
                          text, count=1, flags=re.S)
            text = re.sub(r'<aside class="blog-latest".*?</aside>', '', text, flags=re.S)
            text = text.replace('<div class="blog-detail-layout">', '')
            text = text.replace('</div><!-- blog-detail-layout -->', '')
            text = text.replace('<article>', '<div class="blog-detail-layout"><article>', 1)
            text = text.replace('</article>', '</article>' + sidebar + '</div><!-- blog-detail-layout -->', 1)
            file.write_text(text)


if __name__ == "__main__":
    render_blog()
