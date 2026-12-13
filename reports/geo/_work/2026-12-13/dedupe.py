import io

p = "sitemap.xml"
with open(p, encoding="utf-8") as f:
    lines = f.readlines()

start, end = 11908 - 1, 11931  # 0-based slice [11907:11931] covers lines 11908..11931
removed = lines[start:end]
assert all("what-is-security-seal" in l or l.strip() in ("<url>", "</url>", "") or "lastmod" in l or "changefreq" in l or "priority" in l for l in removed), removed
assert removed[0].strip() == "<url>", removed[0]
assert "</url>" in removed[-1], removed[-1]

new = lines[:start] + lines[end:]
with open(p, "w", encoding="utf-8", newline="") as f:
    f.writelines(new)

print("removed lines:", len(removed))
for l in removed:
    if "loc" in l:
        print("  dropped dup:", l.strip())
