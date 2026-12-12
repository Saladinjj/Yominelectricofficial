import json
from pathlib import Path

p = Path(__file__).with_name("geometry-diff-2026-12-12.json")
d = json.loads(p.read_text(encoding="utf-8"))

for vp, r in d.items():
    print(f"== {vp}: {r['elements']} elements, {r['differingElements']} differing, maxDelta {r['maxDeltaPx']}px")
    classes = {}
    only_x = 0
    real = []
    for x in r["diffs"]:
        lx, ly, lw, lh = x["live"]
        cx, cy, cw, ch = x["local"]
        if abs(ly - cy) < 1 and abs(lw - cw) < 1 and abs(lh - ch) < 1:
            only_x += 1
            classes[x["cls"]] = classes.get(x["cls"], 0) + 1
        else:
            real.append(x)
    print(f"   vertical/size identical, x-only shift: {only_x}")
    print(f"   classes involved (x-only): {classes}")
    print(f"   genuine layout diffs (y/w/h change): {len(real)}")
    for x in real[:10]:
        print("     ", x["tag"], x["cls"], x["live"], "->", x["local"])
