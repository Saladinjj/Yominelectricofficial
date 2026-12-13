import ssl, urllib.request, urllib.error, json, re, xml.etree.ElementTree as ET

CTX = ssl.create_default_context()
UA = {
    "OAI-SearchBot": "Mozilla/5.0 (compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot)",
    "GPTBot": "Mozilla/5.0 (compatible; GPTBot/1.2; +https://openai.com/gptbot)",
    "Googlebot": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "Browser": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
}

def get(u, ua, t=30):
    req = urllib.request.Request(u, headers={"User-Agent": ua, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=t, context=CTX) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception as e:
        return -1, str(e).encode()

print("=== re-test of the two timeout cells (30s budget) ===")
for u, name in [("https://www.yominelectric.com/contact", "GPTBot"),
                ("https://www.yominelectric.com/guide/energy-meter-types", "Googlebot")]:
    st, body = get(u, UA[name])
    print(f"  {name:10} {u} -> {st} bytes={len(body)}")

print()
print("=== post-deploy sitemap validation (live) ===")
st, body = get("https://www.yominelectric.com/sitemap.xml", UA["Browser"])
root = ET.fromstring(body)
ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
locs = [e.find("s:loc", ns).text for e in root.findall("s:url", ns)]
print(f"  status={st} bytes={len(body)} urls={len(locs)} unique={len(set(locs))}")
for p in ["/guide/energy-meter-types", "/guide/current-transformer-selection",
          "/guide/voltage-stabilizer-buying-guide", "/compare/single-phase-vs-three-phase-meter",
          "/compare/prepaid-vs-postpaid-meter", "/video/company-overview"]:
    full = "https://www.yominelectric.com" + p
    print(f"  in sitemap: {p} -> {full in locs}")
print("  security-seal dupes:", sum(1 for l in locs if "what-is-security-seal" in l))

print()
print("=== affected canonical URLs live check ===")
for p in ["/", "/guide/energy-meter-types", "/compare/single-phase-vs-three-phase-meter",
          "/guide/current-transformer-selection", "/guide/voltage-stabilizer-buying-guide",
          "/compare/prepaid-vs-postpaid-meter", "/video/company-overview",
          "/products", "/contact", "/blog", "/sitemap.xml", "/robots.txt", "/llms.txt",
          "/products/energy-meter", "/about"]:
    st, body = get("https://www.yominelectric.com" + p, UA["Browser"])
    txt = body.decode("utf-8", "ignore")
    can = re.search(r'rel="canonical" href="([^"]+)"', txt)
    print(f"  {st} bytes={len(body):>7} {p}  canonical={can.group(1) if can else '-'}")
