import re, subprocess, urllib.request, difflib, sys

COMMIT = "d20c8be1"
WT = r"D:\yominelectric-wt-geo-1211"

def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; yomin-verify)",
        "Cache-Control": "no-cache", "Pragma": "no-cache"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, r.read().decode("utf-8", "ignore"), dict(r.headers)

status, live, hdrs = fetch("https://www.yominelectric.com/?final=1")
# Committed file content, exactly as git stores it (LF).
committed = subprocess.run(["git", "show", f"{COMMIT}:index.html"], cwd=WT,
                           capture_output=True, text=True, encoding="utf-8").stdout

live_n = live.replace("\r\n", "\n").replace("\r", "\n")
com_n = committed.replace("\r\n", "\n").replace("\r", "\n")

print(f"status={status} live_bytes={len(live)} committed_bytes={len(committed)}")
print(f"last_modified={hdrs.get('Last-Modified')} etag={hdrs.get('ETag')} vcache={hdrs.get('X-Vercel-Cache')}")
print(f"identical_after_newline_normalisation={live_n.strip() == com_n.strip()}")

if live_n.strip() != com_n.strip():
    sm = difflib.SequenceMatcher(None, com_n, live_n, autojunk=False)
    ops = [o for o in sm.get_opcodes() if o[0] != "equal"]
    print(f"diff_hunks={len(ops)}")
    for tag, i1, i2, j1, j2 in ops[:12]:
        print(f"  {tag}: committed[{i1}:{i2}]={com_n[i1:i2][:160]!r} -> live[{j1}:{j2}]={live_n[j1:j2][:160]!r}")
