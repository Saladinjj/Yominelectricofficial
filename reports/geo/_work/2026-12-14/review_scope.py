import re, json, glob, collections

files = [p for p in glob.glob("**/*.html", recursive=True)
         if not p.startswith(("node_modules", "reports", ".od-skills", "temp", "backend", "LibreChat", "public"))]

bodies = 0
authors = collections.Counter()
dates = collections.Counter()
ratings = collections.Counter()
pages_with = []
visible_ok = []

def collect(o, page):
    global bodies
    if isinstance(o, dict):
        if o.get("@type") == "Review":
            if o.get("reviewBody"):
                bodies += 1
            a = o.get("author")
            if isinstance(a, dict):
                authors[a.get("name", "?")] += 1
            elif isinstance(a, list) and a and isinstance(a[0], dict):
                authors[a[0].get("name", "?")] += 1
            else:
                authors[str(a)] += 1
            dates[str(o.get("datePublished"))] += 1
            rr = o.get("reviewRating") or {}
            if isinstance(rr, dict):
                ratings[str(rr.get("ratingValue"))] += 1
        for v in o.values():
            collect(v, page)
    elif isinstance(o, list):
        for v in o:
            collect(v, page)

for p in files:
    h = open(p, encoding="utf-8", errors="ignore").read()
    if '"Review"' not in h:
        continue
    pages_with.append(p)
    for b in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, re.S | re.I):
        try:
            collect(json.loads(b), p)
        except Exception:
            pass

print("pages with Review:", len(pages_with))
print("review nodes with reviewBody:", bodies)
print("\ndistinct authors:", len(authors))
for k, v in authors.most_common(20):
    print(f"  {v:4d}  {k!r}")
print("\ndates:", dict(list(dates.most_common(10))))
print("ratingValue:", dict(ratings))

# visible review evidence in body of each page that has markup
print("\npages where body mentions review words:")
for p in pages_with[:200]:
    h = open(p, encoding="utf-8", errors="ignore").read()
    body = re.sub(r'<script[^>]*application/ld\+json[^>]*>.*?</script>', '', h, flags=re.S | re.I)
    body_noscript = re.sub(r'<script.*?</script>', '', body, flags=re.S | re.I)
    hits = {k: body_noscript.lower().count(k) for k in ("review", "testimonial", "customer feedback")}
    if any(hits.values()):
        print("  ", p, hits)
