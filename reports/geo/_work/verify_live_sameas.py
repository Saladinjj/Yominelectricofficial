"""Verify the deployed homepage Organization.sameAs set, parsed from live HTML."""
import json
import re
import ssl
import sys
import urllib.request

URL = "https://www.yominelectric.com/"
ctx = ssl.create_default_context()
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (compatible; YominSEO/1.0)"})
with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
    status = r.status
    last_mod = r.headers.get("Last-Modified")
    etag = r.headers.get("ETag")
    age = r.headers.get("Age")
    body = r.read().decode("utf-8", errors="replace")

print(f"status={status} last_modified={last_mod} etag={etag} age={age} chars={len(body)}")

blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', body, re.S)
print(f"jsonld_blocks={len(blocks)}")
org = None
for b in blocks:
    try:
        node = json.loads(b)
    except json.JSONDecodeError as e:
        print(f"PARSE ERROR: {e}")
        continue
    if isinstance(node, dict) and node.get("@type") == "Organization":
        org = node

if not org:
    print("RESULT: FAIL - no Organization node in live HTML")
    sys.exit(1)

same_as = org.get("sameAs", [])
print("sameAs:", json.dumps(same_as, indent=2))
linkedin = "https://www.linkedin.com/company/yominelectric" in same_as
print(f"linkedin_in_sameAs={linkedin}")
print(f"sameAs_count={len(same_as)}")
print(f"RESULT: {'PASS' if linkedin else 'FAIL - not deployed yet'}")
