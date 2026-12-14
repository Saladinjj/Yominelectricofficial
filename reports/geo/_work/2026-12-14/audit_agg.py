import re, json, glob, collections

files = sorted(p for p in glob.glob("**/*.html", recursive=True)
               if not p.startswith(("node_modules", "reports", ".od-skills", "temp", "backend", "LibreChat", "public")))

def page_visible(h):
    body = re.sub(r'<script[^>]*>.*?</script>', '', h, flags=re.S | re.I)
    m = re.search(r'<strong>\s*([0-9]+(?:\.[0-9]+)?)\s*</strong>\s*/\s*5\s*[^<]*?(\d+)\s*verified reviews', body)
    items = len(re.findall(r'class="rev-item"', body))
    stars = re.findall(r'class="rev-stars?"[^>]*>(.*?)</div>', body, re.S)
    return (m.group(1) if m else None, int(m.group(2)) if m else None, items, len(stars))

rows = []
for p in files:
    h = open(p, encoding="utf-8", errors="ignore").read()
    if '"AggregateRating"' not in h:
        continue
    vis_rating, vis_count, vis_items, vis_stars = page_visible(h)
    aggs = []
    for b in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, re.S | re.I):
        try:
            d = json.loads(b)
        except Exception:
            continue
        def collect(o, parent_name=None):
            if isinstance(o, dict):
                nm = o.get("name") if o.get("@type") == "Product" else parent_name
                if o.get("@type") == "AggregateRating":
                    aggs.append((parent_name, o.get("ratingValue"), o.get("reviewCount")))
                for v in o.values():
                    collect(v, nm)
            elif isinstance(o, list):
                for v in o:
                    collect(v, parent_name)
        collect(d)
    rows.append((p, vis_rating, vis_count, vis_items, len(aggs), aggs[:3]))

mismatch = [r for r in rows if r[1] and r[5] and (len(r[5]) == 1) and (str(r[5][0][1]) not in (r[1], r[1] + ".0") or str(r[5][0][2]) != str(r[2]))]
print("pages with AggregateRating:", len(rows))
print("pages with visible summary:", sum(1 for r in rows if r[1]))
print("\n--- single-product pages where JSON-LD vs visible differ ---")
print(f"{'page':70s} visible  ld(rating,count)  items")
n = 0
for p, vr, vc, vi, na, aggs in rows:
    if na != 1 or not vr:
        continue
    a = aggs[0]
    ok = (float(a[1]) == float(vr)) and (int(a[2]) == int(vc))
    if not ok:
        n += 1
        print(f"{p[:70]:70s} {vr}/{vc:<4} {a[1]}/{a[2]:<4} items={vi}")
print("\nmismatched single-product pages:", n)

print("\n--- multi-aggregate pages (listing) ---")
for p, vr, vc, vi, na, aggs in rows:
    if na != 1:
        print(f"{p[:70]:70s} aggs={na} visible={vr}/{vc} items={vi} sample={aggs}")
