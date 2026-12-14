"""Hash the visible text + collect JSON-LD Organization names from live pages."""
import re, sys, json, hashlib, urllib.request, html as htmlmod

PATHS = ["/", "/about", "/contact", "/products/energy-meter",
         "/blog/what-is-din-rail-socket", "/blog/what-is-wound-current-transformer",
         "/guide/energy-meter-types", "/blog"]

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/125.0 Safari/537.36")

def norm(h):
    h = re.sub(r'<script.*?</script>', '', h, flags=re.S | re.I)
    h = re.sub(r'<style.*?</style>', '', h, flags=re.S | re.I)
    h = re.sub(r'<!--.*?-->', '', h, flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', h)
    t = htmlmod.unescape(t)
    return re.sub(r'\s+', ' ', t).strip()

out = {}
for p in PATHS:
    url = "https://www.yominelectric.com" + p
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            body = r.read().decode("utf-8", "replace")
            code = r.status
    except Exception as e:
        out[p] = {"error": str(e)[:120]}
        print(f"{p:45s} ERROR {str(e)[:80]}")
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
    t = norm(body)
    out[p] = {"status": code, "textlen": len(t), "texthash": hashlib.sha256(t.encode()).hexdigest()[:16],
              "h1": (re.search(r'<h1[^>]*>(.*?)</h1>', body, re.S) or [None, ""])[1][:80],
              "org_names": orgs[:4]}
    print(f"{p:45s} {code} len={len(t):6d} hash={out[p]['texthash']} orgs={orgs[:3]}")

json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("saved", sys.argv[1])
