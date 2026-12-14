import json, subprocess, sys

pre = json.load(open("reports/geo/_work/2026-12-14/pre_deploy.json", encoding="utf-8"))
subprocess.run([sys.executable, "reports/geo/_work/2026-12-14/live_text_hash.py",
                "reports/geo/_work/2026-12-14/post_deploy.json"], check=False)
post = json.load(open("reports/geo/_work/2026-12-14/post_deploy.json", encoding="utf-8"))

print("\n=== visible-text equality (pre vs post deploy) ===")
for p in pre:
    a, b = pre[p], post.get(p, {})
    if "error" in a or "error" in b:
        print(f"{p:45s} SKIP pre_err={'error' in a} post_err={'error' in b}")
        continue
    same = a["texthash"] == b["texthash"]
    print(f"{p:45s} text_same={same} len {a['textlen']}->{b['textlen']} | orgs_now={b.get('org_names')}")
