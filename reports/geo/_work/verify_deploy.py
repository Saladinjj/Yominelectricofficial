import time, urllib.request, random, sys

URL = "https://www.yominelectric.com/?cb="
HDRS = {"User-Agent": "Mozilla/5.0 (compatible; yomin-deploy-verify)", "Cache-Control": "no-cache", "Pragma": "no-cache"}
OLD = "12<span>K\u33a1</span>"
NEW = "18<span>K\u33a1</span>"

for i in range(1, 25):
    try:
        req = urllib.request.Request(URL + str(random.randint(1, 10**9)), headers=HDRS)
        with urllib.request.urlopen(req, timeout=25) as r:
            body = r.read().decode("utf-8", "ignore")
            status = r.status
        if NEW in body and OLD not in body:
            print(f"DEPLOYED at attempt {i} status={status} bytes={len(body)}")
            sys.exit(0)
        if OLD in body:
            print(f"attempt {i}: still serving old value (status {status})")
        else:
            print(f"attempt {i}: neither token found (status {status}) - investigate")
    except Exception as e:
        print(f"attempt {i}: ERR {e}")
    time.sleep(15)

print("NOT DEPLOYED after 24 attempts")
sys.exit(1)
