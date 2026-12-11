"""Day 1 GEO fact-ledger extractor for yominelectric.com.

Scans the production-equivalent tree (clean worktree at origin/main) for entity facts
that AI answer engines are most likely to quote, and reports every distinct value with
its source file so conflicts are visible rather than assumed.
"""
import re, json, os, sys, collections

ROOT = sys.argv[1] if len(sys.argv) > 1 else r"D:\yominelectric-wt-geo-1211"
PAGES = ["index.html", "about.html", "contact.html", "process.html", "products.html", "solutions.html"]
EXTRA = ["llms.txt"]

def text_of(path):
    p = os.path.join(ROOT, path)
    if not os.path.exists(p):
        return None
    raw = open(p, encoding="utf-8", errors="ignore").read()
    # Strip non-visible blocks for "visible" extraction, keep raw for JSON-LD.
    vis = re.sub(r"<script.*?</script>", " ", raw, flags=re.S | re.I)
    vis = re.sub(r"<style.*?</style>", " ", vis, flags=re.S | re.I)
    vis = re.sub(r"<!--.*?-->", " ", vis, flags=re.S)
    vis = re.sub(r"<[^>]+>", " ", vis)
    vis = re.sub(r"&nbsp;", " ", vis)
    vis = re.sub(r"\s+", " ", vis)
    return raw, vis

PATTERNS = {
    "phone":      r"\+?\d{1,3}[\s\-]?\d{2,4}[\s\-]?\d{3,4}[\s\-]?\d{3,4}",
    "email":      r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}",
    "area_m2":    r"(\d[\d,\.]*)\s*(?:m²|m2|㎡|K㎡|k㎡)",
    "employees":  r"(\d{2,4})\s*\+?\s*(?:Employees|engineers|technicians|staff|workers)",
    "countries":  r"(\d{2,3})\s*\+?\s*(?:Countries|countries)",
    "years":      r"(\d{2})\s*\+?\s*(?:Years|years)\s*(?:of)?",
    "founded":    r"(?:Est\.|founded(?:\s*in)?|since)\s*(19\d{2}|20\d{2})",
    "address":    r"((?:Qiaoqian|Liushi|Yueqing|Wenzhou|Hong Kong|Zhejiang)[A-Za-z0-9,\.\s\-]{0,80})",
    "cert":       r"\b(ISO\s?9001|IEC\s?62053[\-\d]*|IEC\s?60947[\-\d]*|IEC\s?61439|ANSI\s?C12[\-\d]*|MID|KEMA|DNV\s?GL|CB|CCC|CE|RoHS|UKCA|SGS|TUV|UL)\b",
    "product_ct": r"(\d[\d,]{1,6})\s*\+?\s*(?:Products|products|SKUs|models)",
}

def scan(path):
    t = text_of(path)
    if t is None:
        return None
    raw, vis = t
    found = collections.defaultdict(collections.Counter)
    for key, pat in PATTERNS.items():
        for m in re.finditer(pat, vis, re.I):
            val = m.group(1) if m.groups() else m.group(0)
            val = re.sub(r"\s+", " ", val).strip(" ,.")
            if key == "phone" and len(re.sub(r"\D", "", val)) < 9:
                continue
            if key == "address" and len(val) < 8:
                continue
            found[key][val] += 1
    return found, raw

ledger = collections.defaultdict(lambda: collections.defaultdict(set))
presence = {}
for page in PAGES + EXTRA:
    r = scan(page)
    if r is None:
        print(f"MISSING: {page}")
        continue
    found, raw = r
    presence[page] = {k: dict(v) for k, v in found.items()}
    for key, counter in found.items():
        for val in counter:
            ledger[key][val].add(page)

# Organization JSON-LD, if present
org = None
for page in PAGES:
    p = os.path.join(ROOT, page)
    if not os.path.exists(p):
        continue
    raw = open(p, encoding="utf-8", errors="ignore").read()
    for block in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', raw, re.S | re.I):
        try:
            d = json.loads(block)
        except Exception:
            continue
        items = d if isinstance(d, list) else [d]
        for it in items:
            if isinstance(it, dict) and it.get("@type") == "Organization":
                org = (page, it)

out = {"root": ROOT, "pages": presence, "ledger": {}, "organization_jsonld": org}
for key, vals in ledger.items():
    out["ledger"][key] = {v: sorted(s) for v, s in vals.items()}

print(json.dumps(out, indent=1, ensure_ascii=False)[:200])
json.dump(out, open(os.path.join(r"D:\yominelectric-main\reports\geo\_work", "fact-ledger-raw-2026-12-11.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

print("\n=== CONFLICT SUMMARY ===")
for key, vals in sorted(ledger.items()):
    print(f"\n## {key}  ({len(vals)} distinct value(s))")
    for v, srcs in sorted(vals.items(), key=lambda x: -len(x[1])):
        print(f"   {v!r:42s} <- {', '.join(sorted(srcs))}")
