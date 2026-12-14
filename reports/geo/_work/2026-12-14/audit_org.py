import re, json, glob, collections

files = sorted(p for p in glob.glob("**/*.html", recursive=True)
               if not p.startswith(("node_modules", "reports", ".od-skills", "temp", "backend", "LibreChat", "public")))

name_by_page = collections.defaultdict(collections.Counter)
addr_nodes = []
tel_nodes = []
sameas_sets = collections.Counter()
org_fields = collections.Counter()
samples = {}

def collect(o, page, top=True):
    if isinstance(o, dict):
        if o.get("@type") == "Organization":
            nm = o.get("name")
            name_by_page[page][str(nm)] += 1
            for k in o.keys():
                org_fields[k] += 1
            if "address" in o:
                addr_nodes.append((page, nm, json.dumps(o["address"], ensure_ascii=False)))
            if "telephone" in o:
                tel_nodes.append((page, nm, o["telephone"]))
            if "sameAs" in o:
                sameas_sets[json.dumps(o["sameAs"], ensure_ascii=False)] += 1
            if page not in samples:
                samples[page] = {k: o[k] for k in o if k in ("@type", "name", "url", "logo", "address", "telephone", "email", "sameAs", "@id", "description", "foundingDate", "numberOfEmployees")}
        for v in o.values():
            collect(v, page, False)
    elif isinstance(o, list):
        for v in o:
            collect(v, page, False)

for p in files:
    h = open(p, encoding="utf-8", errors="ignore").read()
    if '"Organization"' not in h:
        continue
    for b in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, re.S | re.I):
        try:
            collect(json.loads(b), p)
        except Exception:
            pass

print("pages carrying Organization:", len(name_by_page))
tot = sum(sum(c.values()) for c in name_by_page.values())
print("Organization nodes:", tot)
print("\nname variants:")
for k, v in collections.Counter({n: sum(c[n] for c in name_by_page.values()) for n in set().union(*[c.keys() for c in name_by_page.values()])}).most_common():
    print(f"  {v:5d}  {k!r}")

print("\norg fields present (node counts):")
for k, v in org_fields.most_common():
    print(f"  {v:5d}  {k}")

print("\nnodes with address:", len(addr_nodes))
for a in addr_nodes[:8]:
    print("  ", a[0], "|", a[1], "|", a[2])

print("\nnodes with telephone:", len(tel_nodes), tel_nodes[:5])
print("\ndistinct sameAs sets:")
for k, v in sameas_sets.most_common():
    print(f"  {v:5d}  {k}")

print("\npages with >1 name variant:")
for p, c in name_by_page.items():
    if len(c) > 1:
        print("  ", p, dict(c))
print("\nper-name page counts:")
np = collections.defaultdict(set)
for p, c in name_by_page.items():
    for n in c:
        np[n].add(p)
for n, ps in np.items():
    print(f"  {len(ps):5d} pages  {n!r}")
print("\nsample index.html org:", json.dumps(samples.get("index.html"), ensure_ascii=False, indent=1))
print("\nsample products/energy-meter.html org:", json.dumps(samples.get("products/energy-meter.html") or samples.get("products\\energy-meter.html"), ensure_ascii=False, indent=1))
