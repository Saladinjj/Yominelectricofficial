import re, os, sys

files = ["blog/busbar-processing-machine-guide.html", "blog/busbar-short-circuit-withstand.html",
         "blog/what-is-din-rail-socket.html", "blog/what-is-wound-current-transformer.html"]
langs = ["", "-fr", "-es", "-ar"]
sm = open("sitemap.xml", encoding="utf-8").read()
locs = re.findall(r"<loc>(.*?)</loc>", sm)
print("sitemap locs:", len(locs), "unique:", len(set(locs)))

def lastmod_for(u):
    m = re.search(r"<loc>" + re.escape(u) + r"</loc>\s*<lastmod>(.*?)</lastmod>", sm)
    return m.group(1) if m else "ABSENT"

rows = []
for f in files:
    base = f[:-5]
    for L in langs:
        p = f"{base}{L}.html"
        if not os.path.exists(p):
            print("MISSING FILE", p)
            continue
        h = open(p, encoding="utf-8").read()
        lang = re.search(r'<html[^>]*\blang="([^"]+)"', h)
        dirn = re.search(r'<html[^>]*\bdir="([^"]+)"', h)
        can = re.findall(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', h)
        hl = re.findall(r'<link[^>]+hreflang="([^"]+)"\s+href="([^"]+)"', h)
        if len(hl) < 5:
            hl = re.findall(r'<link[^>]+hreflang="([^"]+)"[^>]*href="([^"]+)"', h)
        ld = len(re.findall(r'application/ld\+json', h))
        cjk = len(re.findall(r'[\u4e00-\u9fff]', h))
        url = "https://www.yominelectric.com/" + p[:-5]
        canok = can and can[0].rstrip("/") == url.rstrip("/")
        print(f"{p:52s} lang={(lang.group(1) if lang else '?'):3s} dir={(dirn.group(1) if dirn else '-'):3s} "
              f"can={'SELF' if canok else (can[0] if can else 'NONE')} hl={len(hl)} ld={ld} cjk={cjk} "
              f"sitemap={url in locs} lastmod={lastmod_for(url)}")
