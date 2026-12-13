import os, re, json, sys
from collections import Counter

ROOT = r"D:\yominelectric-wt-geo-1211"
BASE = "https://www.yominelectric.com"

def parse(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        txt = f.read()
    entries = {}
    for m in re.finditer(r"<url>(.*?)</url>", txt, re.S):
        block = m.group(1)
        loc = re.search(r"<loc>(.*?)</loc>", block)
        lm = re.search(r"<lastmod>(.*?)</lastmod>", block)
        if loc:
            entries[loc.group(1).strip()] = lm.group(1).strip() if lm else None
    return entries

sm = parse("sitemap.xml")
smm = parse("sitemap-main.xml")

# on-disk pages
disk_urls = set()
for dirpath, dirnames, filenames in os.walk(ROOT):
    rel = os.path.relpath(dirpath, ROOT).replace("\\", "/")
    if any(seg in (".git", "node_modules", "reports", "backend", "browser-results", "temp", ".vercel") for seg in rel.split("/")):
        continue
    for fn in filenames:
        if not fn.endswith(".html"):
            continue
        if fn == "404.html":
            continue
        p = fn[:-5]
        url = BASE + "/" + (p if rel == "." else rel + "/" + p)
        disk_urls.add(url)

def norm(u):
    return u.rstrip("/") if u != BASE + "/" else u

disk_n = {norm(u) for u in disk_urls}
sm_n = {norm(u) for u in sm}
smm_n = {norm(u) for u in smm}

blog_disk = {u for u in disk_n if "/blog/" in u}
blog_sm = {u for u in sm_n if "/blog/" in u}
blog_smm = {u for u in smm_n if "/blog/" in u}

print("sitemap.xml locs:", len(sm))
print("sitemap-main.xml locs:", len(smm))
print("disk html pages:", len(disk_n))
print("blog disk:", len(blog_disk), "| blog in sitemap.xml:", len(blog_sm), "| blog in sitemap-main:", len(blog_smm))
print()
missing_from_sm = sorted(blog_disk - blog_sm)
missing_from_smm = sorted(blog_disk - blog_smm)
ghost_in_sm = sorted(blog_sm - blog_disk)
print("blog on disk MISSING from sitemap.xml:", len(missing_from_sm))
for u in missing_from_sm[:40]:
    print("  -", u)
print("blog on disk MISSING from sitemap-main.xml:", len(missing_from_smm))
print("blog in sitemap.xml but NOT on disk:", len(ghost_in_sm))
for u in ghost_in_sm[:20]:
    print("  ghost:", u)

# non-blog coverage in sitemap.xml
nonblog_disk = disk_n - blog_disk
nonblog_sm = sm_n - blog_sm
print()
print("non-blog disk:", len(nonblog_disk), "| non-blog in sitemap.xml:", len(nonblog_sm))
miss_nb = sorted(nonblog_disk - nonblog_sm)
print("non-blog on disk MISSING from sitemap.xml:", len(miss_nb))
for u in miss_nb[:25]:
    print("  -", u)

# lastmod distribution in sitemap.xml
lms = Counter(v for v in sm.values())
print()
print("sitemap.xml lastmod values (top 8):")
for k, v in lms.most_common(8):
    print("  ", k, v)

# Check newest blog files are present with recent lastmod
newest = sorted(((os.path.getmtime(os.path.join(dp, fn)), os.path.join(dp, fn)) for dp, _, fns in os.walk(os.path.join(ROOT, "blog")) for fn in fns if fn.endswith(".html")), reverse=True)[:10]
print()
print("newest blog files -> sitemap.xml lastmod:")
for mt, fp in newest:
    import datetime
    p = os.path.basename(fp)[:-5]
    u = BASE + "/blog/" + p
    print("  ", p, datetime.date.fromtimestamp(mt).isoformat(), "| sitemap lastmod:", sm.get(u, "ABSENT"))

json.dump({"missing_from_sitemap_xml": missing_from_sm, "ghost_in_sitemap_xml": ghost_in_sm,
           "missing_nonblog": miss_nb, "counts": {"sm": len(sm), "smm": len(smm), "disk": len(disk_n),
           "blog_disk": len(blog_disk), "blog_sm": len(blog_sm), "blog_smm": len(blog_smm)}},
          open(os.path.join(os.path.dirname(__file__), "sitemap_audit.json"), "w", encoding="utf-8"), indent=1)
