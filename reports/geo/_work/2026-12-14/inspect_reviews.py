import re, json, collections, glob

p = "products/energy-meter.html"
h = open(p, encoding="utf-8").read()
blocks = re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, re.S | re.I)
print("blocks:", len(blocks))
for i, b in enumerate(blocks):
    d = json.loads(b)
    s = json.dumps(d, ensure_ascii=False)
    print(f"--- block {i} len={len(b)} has Review={'Review' in s} has AggregateRating={'AggregateRating' in s}")
    if 'Review' in s:
        # print first Review node
        def find(o):
            if isinstance(o, dict):
                if o.get("@type") == "Review":
                    return o
                for v in o.values():
                    r = find(v)
                    if r: return r
            elif isinstance(o, list):
                for v in o:
                    r = find(v)
                    if r: return r
        rev = find(d)
        print(json.dumps(rev, ensure_ascii=False, indent=1)[:1200])
        def findar(o):
            if isinstance(o, dict):
                if o.get("@type") == "AggregateRating":
                    return o
                for v in o.values():
                    r = findar(v)
                    if r: return r
            elif isinstance(o, list):
                for v in o:
                    r = findar(v)
                    if r: return r
        print("AGG:", json.dumps(findar(d), ensure_ascii=False))

# how many Review nodes per page, and does page contain visible review-ish text?
tot = 0
pages = collections.Counter()
for f in glob.glob("products/**/*.html", recursive=True) + ["products.html", "product.html"]:
    hh = open(f, encoding="utf-8", errors="ignore").read()
    n = len(re.findall(r'"@type"\s*:\s*"Review"', hh))
    if n:
        pages[f] = n
        tot += n
print("\nproduct pages with Review nodes:", len(pages), "total nodes:", tot)
for k, v in pages.most_common(8):
    print(f"  {v:4d}  {k}")

# visible review text markers in energy-meter page body (outside ld+json)
body = re.sub(r'<script[^>]*application/ld\+json[^>]*>.*?</script>', '', h, flags=re.S | re.I)
for kw in ["review", "Review", "rating", "Rating", "star", "testimonial", "Testimonial", "customer said"]:
    print(f"body contains {kw!r}:", body.count(kw))
