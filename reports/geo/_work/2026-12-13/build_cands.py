import json, re

d = json.load(open("sitemap_audit.json", encoding="utf-8"))
bad = re.compile(r"/\.od-skills/|google[0-9a-f]{6,}|pinterest-|yandex_|/index$|/product$|blog-indexing-report|blog-voltage-stabilizer-guide|blogger-geo")
keep = [u for u in d["missing_nonblog"] if not bad.search(u)]
keep += [u for u in d["missing_from_sitemap_xml"] if u.endswith("what-is-prepaid-meter")]
open("cands.txt", "w", encoding="utf-8").write("\n".join(keep))
print("candidates:", len(keep))
for u in keep:
    print(" ", u)
