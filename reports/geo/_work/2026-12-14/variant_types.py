import re, json, glob, collections

files = sorted(p for p in glob.glob("**/*.html", recursive=True)
               if not p.startswith(("node_modules", "reports", ".od-skills", "temp", "backend", "LibreChat", "public")))

variants = {"YOMIN Electric Co., Ltd.", "Yomin Electric", "YOMIN Electric",
            "Yomin Electric Co., Ltd.", "Zhejiang Yomin Electric Co., Ltd."}
holder = collections.Counter()

def walk(o, path_types):
    if isinstance(o, dict):
        t = o.get("@type")
        ts = path_types + ([t] if isinstance(t, str) else [])
        if "name" in o and isinstance(o["name"], str) and o["name"] in variants:
            holder[(o["name"], t if isinstance(t, str) else str(t))] += 1
        for k, v in o.items():
            walk(v, ts)
    elif isinstance(o, list):
        for v in o:
            walk(v, path_types)

for p in files:
    h = open(p, encoding="utf-8", errors="ignore").read()
    if not any(v in h for v in variants):
        continue
    for b in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, re.S | re.I):
        try:
            walk(json.loads(b), [])
        except Exception:
            pass

for (name, t), c in holder.most_common():
    print(f"{c:6d}  type={t:14s}  name={name!r}")
