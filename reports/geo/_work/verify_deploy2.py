import time, urllib.request, random, sys, email.utils

URL = "https://www.yominelectric.com/?cb="
HDRS = {"User-Agent": "Mozilla/5.0 (compatible; yomin-deploy-verify)", "Cache-Control": "no-cache", "Pragma": "no-cache"}
NEW = "18<span>K\u33a1</span>"
OLD = "12<span>K\u33a1</span>"
ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 14

for i in range(1, ITERS + 1):
    try:
        req = urllib.request.Request(URL + str(random.randint(1, 10**9)), headers=HDRS)
        with urllib.request.urlopen(req, timeout=25) as r:
            body = r.read().decode("utf-8", "ignore")
            status = r.status
            lm = r.headers.get("Last-Modified")
            vcache = r.headers.get("X-Vercel-Cache")
        tag = "NEW-LIVE" if (NEW in body and OLD not in body) else ("OLD" if OLD in body else "UNKNOWN")
        print(f"[{time.strftime('%H:%M:%SZ', time.gmtime())}] attempt {i} status={status} bytes={len(body)} tag={tag} lastmod={lm} vcache={vcache}", flush=True)
        if tag == "NEW-LIVE":
            print("DEPLOY_CONFIRMED", flush=True)
            sys.exit(0)
    except Exception as e:
        print(f"[{time.strftime('%H:%M:%SZ', time.gmtime())}] attempt {i} ERR {e}", flush=True)
    time.sleep(20)

print("STILL_PENDING", flush=True)
sys.exit(2)
