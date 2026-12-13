import json, re, ssl, urllib.request, urllib.error, sys, time

CTX = ssl.create_default_context()
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

CANDS = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]

def get(url, ua=UA, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
            body = r.read()
            return r.status, r.geturl(), dict(r.headers), body
    except urllib.error.HTTPError as e:
        return e.code, url, dict(e.headers or {}), b""
    except Exception as e:
        return -1, url, {"error": str(e)}, b""

out = []
for u in CANDS:
    st, final, hdr, body = get(u)
    txt = body.decode("utf-8", "ignore")
    can = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', txt, re.I)
    can2 = re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]*rel=["\']canonical', txt, re.I)
    rob = re.search(r'<meta[^>]+name=["\']robots["\'][^>]*content=["\']([^"\']+)', txt, re.I)
    ttl = re.search(r"<title[^>]*>(.*?)</title>", txt, re.S | re.I)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", txt, re.S | re.I)
    ld = len(re.findall(r'application/ld\+json', txt))
    rec = {
        "url": u, "status": st, "final": final, "bytes": len(body),
        "canonical": (can or can2).group(1).strip() if (can or can2) else None,
        "robots": rob.group(1).strip() if rob else None,
        "title": re.sub(r"\s+", " ", (ttl.group(1).strip() if ttl else ""))[:110],
        "h1": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h1.group(1)).strip())[:90] if h1 else None,
        "jsonld_blocks": ld,
    }
    out.append(rec)
    print(f'{st:>4} ld={ld} can={rec["canonical"]} | {u}')
    time.sleep(0.15)

json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), indent=1)
