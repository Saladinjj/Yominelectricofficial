"""Validate JSON-LD blocks after the Day-2 sameAs entity-reconciliation edit."""
import json
import re
import sys
from pathlib import Path

page = Path(sys.argv[1] if len(sys.argv) > 1 else "index.html")
s = page.read_text(encoding="utf-8")
blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
print(f"file: {page}")
print(f"jsonld blocks: {len(blocks)}")

parsed = []
for i, b in enumerate(blocks):
    try:
        parsed.append(json.loads(b))
    except json.JSONDecodeError as e:
        print(f"BLOCK {i} PARSE ERROR: {e}")
        sys.exit(1)

org = next((p for p in parsed if isinstance(p, dict) and p.get("@type") == "Organization"), None)
if org:
    print("org name:", org.get("name"))
    print("sameAs:", json.dumps(org.get("sameAs"), indent=2))
    print("sameAs count:", len(org.get("sameAs", [])))
    print("telephone:", org["contactPoint"][0].get("telephone"))
    print("numberOfEmployees:", org.get("numberOfEmployees"))
else:
    print("NO Organization node found")

# duplicate-key scan (a real structured-data failure mode)
def dup_hook(pairs):
    seen = {}
    for k, v in pairs:
        if k in seen:
            print(f"DUPLICATE KEY: {k}")
        seen[k] = v
    return seen

for b in blocks:
    json.loads(b, object_pairs_hook=dup_hook)

print("CJK chars in file:", len(re.findall(r'[\u4e00-\u9fff]', s)))
print("RESULT: JSON-LD OK")
