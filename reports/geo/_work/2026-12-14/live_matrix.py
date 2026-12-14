"""Post-deploy live matrix: status codes + Organization name on a broad sample."""
import re, json, urllib.request, collections

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/125.0 Safari/537.36")

PATHS = [
    "/", "/about", "/contact", "/process", "/products", "/blog", "/solutions",
    "/energy-meter", "/aluminum-busbar", "/current-transformer", "/fuse-protection",
    "/terminal-connector", "/voltage-stabilizer-regulator", "/solar-pv-products",
    "/guide/energy-meter-types", "/guide/current-transformer-selection",
    "/compare/single-phase-vs-three-phase-meter", "/video/company-overview",
    "/blog/what-is-din-rail-socket", "/blog/what-is-din-rail-socket-fr",
    "/blog/busbar-processing-machine-guide", "/blog/busbar-short-circuit-withstand-ar",
    "/blog/what-is-wound-current-transformer-es", "/product",
    "/products/energy-meter", "/sitemap.xml", "/robots.txt", "/llms.txt",
]

names = collections.Counter()
fails = []
rows = []

for p in PATHS:
    url = "https://www.yominelectric.com" + p
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            body = r.read().decode("utf-8", "replace")
            code = r.status
    except Exception as e:
        fails.append((p, str(e)[:90]))
        rows.append((p, "ERR", 0, ""))
        continue
    orgs = []
    for b in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', body, re.S | re.I):
        try:
            d = json.loads(b)
        except Exception:
            continue
        def walk(o):
            if isinstance(o, dict):
                if o.get("@type") == "Organization":
                    orgs.append(o.get("name"))
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
        walk(d)
    for o in orgs:
        names[o] += 1
    rows.append((p, code, len(body), f"{len(orgs)} org: {sorted(set(orgs))}" if orgs else ""))

print(f"{'path':50s} {'code':>4s} {'bytes':>8s}  org")
for p, c, n, o in rows:
    print(f"{p:50s} {str(c):>4s} {n:>8d}  {o}")

print("\nOrganization names observed live:", dict(names))
print("failures:", fails)
sm = None
req = urllib.request.Request("https://www.yominelectric.com/sitemap.xml", headers={"User-Agent": UA})
with urllib.request.urlopen(req, timeout=45) as r:
    sm = r.read().decode("utf-8", "replace")
locs = re.findall(r"<loc>(.*?)</loc>", sm)
print("live sitemap: urls=", len(locs), "unique=", len(set(locs)),
      "| new batch present:", sum(1 for u in locs if "din-rail-socket" in u or "wound-current-transformer" in u or "busbar-processing-machine" in u or "busbar-short-circuit" in u))
