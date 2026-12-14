import re, os, json, glob, collections

root = "."
htmls = [p for p in glob.glob("**/*.html", recursive=True)
         if not p.startswith(("node_modules", "reports", ".od-skills", "temp", "backend", "LibreChat", "public"))]

types = collections.Counter()
review_pages = []
rating_pages = []
author_vals = collections.Counter()
telephones = collections.Counter()
emails = collections.Counter()
bad_json = []
dupkey = []

def walk(o, found):
    if isinstance(o, dict):
        for k, v in o.items():
            found.append(k)
            walk(v, found)
    elif isinstance(o, list):
        for v in o:
            walk(v, found)

def find_addr(o, acc):
    if isinstance(o, dict):
        if o.get("@type") in ("PostalAddress", "Organization", "LocalBusiness") or "address" in o:
            a = o.get("address")
            if isinstance(a, dict):
                acc.append(json.dumps({k: a.get(k) for k in ("streetAddress", "addressLocality", "addressRegion", "postalCode", "addressCountry")}, ensure_ascii=False))
            if o.get("telephone"):
                acc.append("TEL:" + str(o["telephone"]))
            if o.get("email"):
                acc.append("MAIL:" + str(o["email"]))
        for v in o.values():
            find_addr(v, acc)
    elif isinstance(o, list):
        for v in o:
            find_addr(v, acc)

addrs = collections.Counter()

for p in htmls:
    try:
        h = open(p, encoding="utf-8", errors="ignore").read()
    except Exception:
        continue
    blocks = re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, re.S | re.I)
    for b in blocks:
        try:
            d = json.loads(b)
        except Exception as e:
            bad_json.append((p, str(e)[:80]))
            continue
        s = json.dumps(d, ensure_ascii=False)
        for t in re.findall(r'"@type"\s*:\s*"([^"]+)"', s):
            types[t] += 1
        if re.search(r'"@type"\s*:\s*"AggregateRating"', s):
            rating_pages.append(p)
        if re.search(r'"@type"\s*:\s*"Review"', s):
            review_pages.append(p)
        for a in re.findall(r'"author"\s*:\s*\{[^}]*"name"\s*:\s*"([^"]*)"', s):
            author_vals[a] += 1
        for t in re.findall(r'"telephone"\s*:\s*"([^"]*)"', s):
            telephones[t] += 1
        for m in re.findall(r'"email"\s*:\s*"([^"]*)"', s):
            emails[m] += 1
        acc = []
        find_addr(d, acc)
        for a in acc:
            addrs[a] += 1

print("HTML files scanned:", len(htmls))
print("JSON-LD parse errors:", len(bad_json))
for b in bad_json[:10]:
    print("  BAD:", b)
print("\n@type counts (top):")
for k, v in types.most_common(25):
    print(f"  {v:5d}  {k}")
print("\nAggregateRating pages:", len(rating_pages), rating_pages[:10])
print("Review pages:", len(review_pages), review_pages[:10])
print("\ntelephone values:")
for k, v in telephones.most_common():
    print(f"  {v:5d}  {k}")
print("\nemail values:")
for k, v in emails.most_common():
    print(f"  {v:5d}  {k}")
print("\naddress values:")
for k, v in addrs.most_common():
    print(f"  {v:5d}  {k}")
print("\nauthor values:")
for k, v in author_vals.most_common(15):
    print(f"  {v:5d}  {k}")
