"""Day 2 post-deploy functional verification of the homepage (production)."""
import json
import re
import urllib.request

URL = "https://www.yominelectric.com/?fn=1"
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (compatible; YominSEO/1.0)"})
with urllib.request.urlopen(req, timeout=30) as r:
    body = r.read().decode("utf-8", errors="replace")

def has(pat, s=body):
    return bool(re.search(pat, s, re.S))

checks = []
checks.append(("status 200, body size", len(body) > 100000, f"{len(body)} chars"))
checks.append(("title", has(r"<title>Yomin Electric — Energy Meters, CTs & Voltage Regulators Manufacturer</title>"), re.search(r"<title>(.*?)</title>", body, re.S).group(1)[:90]))
canon = re.search(r'<link rel="canonical" href="([^"]+)"', body)
checks.append(("canonical self", bool(canon) and canon.group(1) == "https://www.yominelectric.com/", canon.group(1) if canon else "missing"))
robots = re.search(r'<meta name="robots" content="([^"]+)"', body)
checks.append(("meta robots index,follow", bool(robots) and "index" in robots.group(1) and "follow" in robots.group(1), robots.group(1) if robots else "missing"))
checks.append(("single h1", len(re.findall(r"<h1", body)) == 1, str(len(re.findall(r"<h1", body)))))
nav_links = re.findall(r'<a[^>]+href="([^"]+)"', body[body.find("<nav"):body.find("</nav>")] if "<nav" in body else "")
checks.append(("nav links present", len(nav_links) >= 20, f"{len(nav_links)} anchors"))
prod_links = set(re.findall(r'href="(/products/[a-z0-9\-]+)"', body))
checks.append(("product category links", len(prod_links) >= 12, f"{len(prod_links)} distinct"))
checks.append(("enquiry path /contact linked", has(r'href="/contact"'), "present"))
checks.append(("stats band 18K㎡", has(r"18<span>K㎡</span>"), "present"))
checks.append(("no 12K㎡ regression", not has(r"12<span>K㎡</span>"), "absent"))
checks.append(("no aggregateRating", not has(r"aggregateRating"), "absent"))
checks.append(("no Review markup", not has(r'"@type"\s*:\s*"Review"'), "absent"))

blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', body, re.S)
types, ok = [], True
for b in blocks:
    try:
        n = json.loads(b)
        types.append(n.get("@type"))
    except json.JSONDecodeError:
        ok = False
checks.append(("jsonld blocks parse", ok, f"{len(blocks)} blocks: {types}"))

org = None
for b in blocks:
    try:
        n = json.loads(b)
        if isinstance(n, dict) and n.get("@type") == "Organization":
            org = n
    except json.JSONDecodeError:
        pass
sa = org.get("sameAs", []) if org else []
checks.append(("Organization.sameAs has LinkedIn", "https://www.linkedin.com/company/yominelectric" in sa, f"{len(sa)} entries"))
checks.append(("Organization name", bool(org) and org.get("name") == "Zhejiang Yomin Electric Co., Ltd.", org.get("name") if org else "-"))

hreflang = re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', body)
checks.append(("hreflang alternates", len(hreflang) >= 4, f"{len(hreflang)}: {[h for h, _ in hreflang]}"))

fails = 0
for name, cond, detail in checks:
    status = "PASS" if cond else "FAIL"
    if not cond:
        fails += 1
    print(f"{status:4} | {name:32} | {detail}")
print(f"\nRESULT: {len(checks)-fails}/{len(checks)} passed, {fails} failed")
