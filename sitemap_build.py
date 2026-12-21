# -*- coding: utf-8 -*-
"""Post-build sitemap layer: runs after catalog3.py.
- /services/sitemap.xml      = sitemapindex (alias of sitemap_index.xml)
- /services/sitemap-pages.xml= all service pages, articles, city pages, indexes
- sitemap_index.xml          = gets sitemap-pages.xml added
"""
import io, os

OUT = "_site"
BASE = "https://mia-team-eg.github.io/services/"
LANGS = ["ar", "en", "fr", "de", "es", "it", "pt"]


def main():
    pages = []
    for d in ("p", "maqalat", "city"):
        p = os.path.join(OUT, d)
        if os.path.isdir(p):
            for fn in sorted(os.listdir(p)):
                if fn.endswith(".html"):
                    pages.append(BASE + d + "/" + fn)
    pages += [BASE, BASE + "search.html", BASE + "offer.html", BASE + "order.html"]
    pages += [BASE + "s/%s/" % l for l in LANGS]

    io.open(os.path.join(OUT, "sitemap-pages.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join("<url><loc>%s</loc></url>\n" % x for x in pages) + "</urlset>\n")

    idx_path = os.path.join(OUT, "sitemap_index.xml")
    if os.path.exists(idx_path):
        s = io.open(idx_path, encoding="utf-8").read()
        if "sitemap-pages.xml" not in s:
            s = s.replace("</sitemapindex>",
                          "<sitemap><loc>%ssitemap-pages.xml</loc></sitemap>\n</sitemapindex>" % BASE)
            io.open(idx_path, "w", encoding="utf-8").write(s)
    else:
        s = ('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
             "".join("<sitemap><loc>%ssitemap-%s.xml</loc></sitemap>\n" % (BASE, l) for l in LANGS) +
             "<sitemap><loc>%ssitemap-pages.xml</loc></sitemap>\n</sitemapindex>\n" % BASE)
        io.open(idx_path, "w", encoding="utf-8").write(s)

    # Google convention: /services/sitemap.xml must exist
    io.open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(s)
    print("sitemaps: pages=%d index=%d entries" % (len(pages), s.count("<sitemap>")))


if __name__ == "__main__":
    main()
