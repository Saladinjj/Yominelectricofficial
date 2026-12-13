import json, re, ssl, urllib.request, urllib.error, time
CTX = ssl.create_default_context()
UAS = {
    "OAI-SearchBot": "Mozilla/5.0 (compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot)",
    "GPTBot": "Mozilla/5.0 (compatible; GPTBot/1.2; +https://openai.com/gptbot)",
    "PerplexityBot": "Mozilla/5.0 (compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
    "ClaudeBot": "Mozilla/5.0 (compatible; ClaudeBot/1.0; +claudebot@anthropic.com)",
    "Googlebot": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "Browser": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
}
TARGETS = [
    "/", "/about", "/contact", "/products", "/guide/energy-meter-types",
    "/compare/single-phase-vs-three-phase-meter", "/blog", "/blog/what-is-a-prepaid-meter",
    "/llms.txt", "/robots.txt", "/sitemap.xml",
]

def get(u, ua):
    req = urllib.request.Request(u, headers={"User-Agent": ua, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
            b = r.read()
            return r.status, len(b), b
    except urllib.error.HTTPError as e:
        return e.code, 0, b""
    except Exception as e:
        return -1, 0, str(e).encode()

rows = []
for path in TARGETS:
    url = "https://www.yominelectric.com" + path
    row = {"path": path}
    for name, ua in UAS.items():
        st, n, body = get(url, ua)
        row[name] = f"{st}/{n}"
        if name == "Browser":
            row["browser_bytes"] = n
            row["has_jsonld"] = b"application/ld+json" in body
            row["has_title"] = b"<title" in body
        if name == "OAI-SearchBot":
            row["oai_jsonld"] = b"application/ld+json" in body
        time.sleep(0.1)
    rows.append(row)
    print(path, {k: v for k, v in row.items() if k != "path"})

json.dump(rows, open("aicheck.json", "w", encoding="utf-8"), indent=1)

# retry the one URL that errored in probe
for u in ["https://www.yominelectric.com/products/voltage-stabilizer-regulator/manufacturer-tdgc2-3-single-phase-voltage-variac-220v-electric-5kva-variac-transformator",
          "https://www.yominelectric.com/blog/what-is-a-prepaid-meter"]:
    st, n, body = get(u, UAS["Browser"])
    txt = body.decode("utf-8", "ignore")
    can = re.search(r'rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', txt, re.I) or re.search(r'href=["\']([^"\']+)["\'][^>]*rel=["\']canonical', txt, re.I)
    print("RETRY", st, n, can.group(1) if can else None, u)
