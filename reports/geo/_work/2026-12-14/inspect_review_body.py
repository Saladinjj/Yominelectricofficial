import re, json, glob

p = "products/energy-meter/three-phase-380v-four-wire-7p-remote-reading-and-control-wifi-din-rail-smart-energy-meter-with-relay-can-use-a.html"
h = open(p, encoding="utf-8").read()
blocks = re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, re.S | re.I)
body = re.sub(r'<script[^>]*application/ld\+json[^>]*>.*?</script>', '', h, flags=re.S | re.I)

revs = []

def collect(o):
    if isinstance(o, dict):
        if o.get("@type") == "Review":
            revs.append(o)
        for v in o.values():
            collect(v)
    elif isinstance(o, list):
        for v in o:
            collect(v)

for b in blocks:
    try:
        collect(json.loads(b))
    except Exception as e:
        print("parse err", e)

print("review nodes:", len(revs))
shown = 0
for r in revs[:6]:
    rb = (r.get("reviewBody") or "")[:160].replace("\n", " ")
    au = r.get("author")
    nm = au.get("name") if isinstance(au, dict) else au
    visible = rb[:60] in body if rb else None
    print(f"  author={nm!r} date={r.get('datePublished')} rating={(r.get('reviewRating') or {}).get('ratingValue')} visible={visible}")
    print(f"    body: {rb}")
    shown += 1

# what does the body 'review' text look like?
for m in re.finditer(r'.{90}review.{90}', body, re.I | re.S):
    print("CTX:", re.sub(r"\s+", " ", m.group(0))[:200])
