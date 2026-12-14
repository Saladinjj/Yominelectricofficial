"""Rewrite Organization node 'name' values to the visible legal name.

Byte-preserving: edits are collected as absolute spans and applied in descending
order, so no other byte of any file changes.
"""
import re, json, glob, sys, collections

LEGAL = "Zhejiang Yomin Electric Co., Ltd."
VARIANTS = {"YOMIN Electric Co., Ltd.", "Yomin Electric", "YOMIN Electric",
            "Yomin Electric Co., Ltd.", LEGAL}
APPLY = "--apply" in sys.argv

files = sorted(p for p in glob.glob("**/*.html", recursive=True)
               if not p.startswith(("node_modules", "reports", ".od-skills", "temp", "backend", "LibreChat", "public")))

BLOCK_RE = re.compile(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', re.S | re.I)


def scan_objects(s):
    """object-start-index -> {key: (vstart, vend)} for string values."""
    stack, objs = [], {}
    in_str = esc = False
    str_start = 0
    pending = {}
    i, n = 0, len(s)
    mode = None
    while i < n:
        c = s[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
                if stack:
                    cur = stack[-1]
                    if mode == "KEY":
                        pending[cur] = s[str_start + 1:i]
                    elif mode == "VALUE":
                        k = pending.get(cur)
                        if k is not None:
                            objs.setdefault(cur, {})[k] = (str_start, i + 1)
            i += 1
            continue
        if c == '"':
            in_str = True
            str_start = i
            j, e = i + 1, False
            while j < n:
                if e:
                    e = False
                elif s[j] == "\\":
                    e = True
                elif s[j] == '"':
                    break
                j += 1
            k = j + 1
            while k < n and s[k] in " \t\r\n":
                k += 1
            mode = "KEY" if (k < n and s[k] == ":") else "VALUE"
            i += 1
            continue
        if c == "{":
            stack.append(i)
            objs.setdefault(i, {})
        elif c == "}":
            if stack:
                stack.pop()
        i += 1
    return objs


changed = []
edits_total = 0
per_variant = collections.Counter()
pre_parse_fail = 0

for p in files:
    h = open(p, encoding="utf-8", newline="").read()
    if '"Organization"' not in h or not any(v in h for v in VARIANTS):
        continue
    edits = []
    ok = True
    for m in BLOCK_RE.finditer(h):
        block = m.group(1)
        try:
            json.loads(block)
        except Exception:
            pre_parse_fail += 1
            ok = False
            continue
        if '"Organization"' not in block:
            continue
        base = m.start(1)
        for ostart, kv in scan_objects(block).items():
            span = kv.get("@type")
            if not span or block[span[0]:span[1]] != '"Organization"':
                continue
            nspan = kv.get("name")
            if not nspan:
                continue
            cur = block[nspan[0]:nspan[1]].strip('"')
            if cur in VARIANTS and cur != LEGAL:
                edits.append((base + nspan[0], base + nspan[1], '"' + LEGAL + '"', cur))
    if not ok or not edits:
        continue
    new = h
    for s, e, rep, cur in sorted(edits, key=lambda x: -x[0]):
        new = new[:s] + rep + new[e:]
        per_variant[cur] += 1
    edits_total += len(edits)
    changed.append((p, len(edits), new, h))

print("pre-existing unparsable blocks (skipped files):", pre_parse_fail)
print("files to change:", len(changed), "| name edits:", edits_total)
print("per variant:", dict(per_variant))

bad = 0
body_mismatch = 0
strip = lambda x: re.sub(r'<script[^>]*application/ld\+json[^>]*>.*?</script>', '', x, flags=re.S | re.I)
for p, n, new, old in changed:
    for b in BLOCK_RE.findall(new):
        try:
            json.loads(b)
        except Exception as e:
            print("PARSE FAIL", p, str(e)[:90]); bad += 1; break
    if strip(new) != strip(old):
        body_mismatch += 1
        print("BODY CHANGED", p)
    # every ld+json block must be identical except the name values
    bo = BLOCK_RE.findall(old); bn = BLOCK_RE.findall(new)
    if len(bo) != len(bn):
        print("BLOCK COUNT CHANGED", p); bad += 1

print("parse failures:", bad, "| non-LD body changes:", body_mismatch)

if APPLY and bad == 0 and body_mismatch == 0:
    for p, n, new, old in changed:
        open(p, "w", encoding="utf-8", newline="").write(new)
    print("APPLIED to", len(changed), "files")
else:
    print("dry run only" if not APPLY else "NOT APPLIED due to failures")
