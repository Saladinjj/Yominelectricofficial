import re, os, json
ROOT = r"D:\yominelectric-wt-geo-1211"

def visible(path):
    raw = open(os.path.join(ROOT, path), encoding="utf-8", errors="ignore").read()
    v = re.sub(r"<script.*?</script>", " ", raw, flags=re.S | re.I)
    v = re.sub(r"<style.*?</style>", " ", v, flags=re.S | re.I)
    v = re.sub(r"<[^>]+>", " ", v)
    return re.sub(r"\s+", " ", v)

def ctx(text, needle, before=150, after=210, limit=3):
    out, i, n = [], 0, 0
    while n < limit:
        i = text.find(needle, i)
        if i < 0:
            break
        out.append(text[max(0, i - before): i + after])
        i += len(needle); n += 1
    return out

targets = {
    "about.html": ["280", "KEMA", "CB", "CCC", "DNV"],
    "process.html": ["40 ", "QC", "employees"],
    "index.html": ["1411060705", "KEMA", "DNV", "CB ", "CCC"],
    "products.html": ["683", "TUV"],
    "contact.html": ["info@yominelectric.com", "325000", "+86"],
    "llms.txt": ["+86-184-5844-0466", "KEMA", "370"],
}
for page, needles in targets.items():
    t = visible(page)
    print(f"\n########## {page}")
    for nd in needles:
        hits = ctx(t, nd)
        if not hits:
            print(f"  [{nd}] -> NOT FOUND")
            continue
        for h in hits:
            print(f"  [{nd}] ...{h}...")
