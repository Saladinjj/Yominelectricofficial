"""Quantify the blog-article vs sitemap coverage gap (Days 1-14 crawl/index integrity)."""
import random
import re
import ssl
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BLOG = ROOT / "blog"
ctx = ssl.create_default_context()


def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; YominSEO/1.0)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            return r.status, r.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # noqa: BLE001
        return f"ERR:{type(e).__name__}", ""


status, main = fetch("https://www.yominelectric.com/sitemap-main.xml")
sitemap_locs = set(re.findall(r"<loc>(.*?)</loc>", main))
blog_in_sitemap = {u for u in sitemap_locs if "/blog/" in u}

local = sorted(BLOG.glob("*.html"))
local_slugs = {p.stem for p in local}
# English base articles only (exclude -fr/-es/-ar localisations)
base_slugs = {s for s in local_slugs if not s.endswith(("-fr", "-es", "-ar"))}
localised = local_slugs - base_slugs

print(f"sitemap-main status={status} total_locs={len(sitemap_locs)} blog_locs={len(blog_in_sitemap)}")
print(f"local blog html files={len(local)}  base_slugs={len(base_slugs)}  localised={len(localised)}")

sitemap_blog_slugs = set()
for u in blog_in_sitemap:
    sitemap_blog_slugs.add(u.rstrip("/").split("/")[-1])

missing = sorted(base_slugs - sitemap_blog_slugs)
extra = sorted(sitemap_blog_slugs - local_slugs)
print(f"base articles not in sitemap={len(missing)}")
print(f"sitemap blog slugs with no local file={len(extra)}")

random.seed(20261212)
sample = random.sample(missing, min(10, len(missing)))
print("\nSample of sitemap-missing articles -> live status:")
live = {}
for s in sample:
    code, body = fetch(f"https://www.yominelectric.com/blog/{s}")
    canonical = re.search(r'<link rel="canonical" href="([^"]+)"', body)
    robots = re.search(r'<meta name="robots" content="([^"]+)"', body)
    live[s] = code
    print(f"  {s}: HTTP {code} canonical={canonical.group(1) if canonical else 'none'} robots={robots.group(1) if robots else 'none'}")

ok = sum(1 for v in live.values() if v == 200)
print(f"\nsample live 200: {ok}/{len(sample)}")
