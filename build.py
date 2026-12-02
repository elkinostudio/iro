# -*- coding: utf-8 -*-
"""Validate data.py and build docs/index.html for GitHub Pages.
Usage: python3 build.py
"""
import json, re, sys, pathlib, shutil
from data import COLORS, SOURCES, FAMILIES, USES, KASANE, FILM_URL

ROOT = pathlib.Path(__file__).parent
fams = {k for k, _ in FAMILIES}
errors, warns = [], []
seen_k, seen_r = set(), set()
for i, col in enumerate(COLORS):
    tag = f"#{i} {col['kanji']}"
    if not re.fullmatch(r"#[0-9a-f]{6}", col["hex"]): errors.append(f"{tag}: bad hex {col['hex']}")
    if col["family"] not in fams: errors.append(f"{tag}: unknown family {col['family']}")
    for u in col["uses"]:
        if u not in USES: errors.append(f"{tag}: unknown use {u}")
    if col["conf"] not in ("E", "T"): errors.append(f"{tag}: bad conf")
    if col["src"] not in SOURCES: errors.append(f"{tag}: unknown src")
    if col["kanji"] in seen_k: errors.append(f"{tag}: duplicate kanji")
    if col["romaji"].lower() in seen_r: errors.append(f"{tag}: duplicate romaji")
    seen_k.add(col["kanji"]); seen_r.add(col["romaji"].lower())
    if len(col["origin"]) < 30: warns.append(f"{tag}: short origin text")

for k in KASANE:
    for col in (k[4], k[5]):
        if col not in seen_k: errors.append(f"kasane {k[0]}: unknown color {col}")
kasane = [dict(kanji=k[0], romaji=k[1], en=k[2], season=k[3], outer=k[4], inner=k[5], note=k[6]) for k in KASANE]

hexes = {}
for col in COLORS:
    hexes.setdefault(col["hex"], []).append(col["kanji"])
for h, ks in hexes.items():
    if len(ks) > 1: warns.append(f"same swatch {h}: {' / '.join(ks)}")

print(f"{len(COLORS)} colours | documented {sum(c['conf']=='E' for c in COLORS)} | traditional {sum(c['conf']=='T' for c in COLORS)}")
for w in warns: print("WARN", w)
if errors:
    for e in errors: print("ERROR", e)
    sys.exit(1)

# order: by family, then lightness
order = {k: n for n, (k, _) in enumerate(FAMILIES)}
def lum(h):
    r, g, b = (int(h[i:i+2], 16) for i in (1, 3, 5))
    return 0.2126*r + 0.7152*g + 0.0722*b
data = sorted(COLORS, key=lambda c: (order[c["family"]], -lum(c["hex"])))
for n, c in enumerate(data, 1): c["no"] = n

payload = json.dumps({"colors": data, "sources": SOURCES, "families": FAMILIES, "uses": USES, "kasane": kasane},
                     ensure_ascii=False, separators=(",", ":"))
tpl = (ROOT / "template.html").read_text(encoding="utf-8")
out = ROOT / "docs"; out.mkdir(exist_ok=True)
(out / "index.html").write_text(tpl.replace("/*__DATA__*/null", payload).replace("__COUNT__", str(len(data))).replace("__FILM__", FILM_URL), encoding="utf-8")
(out / "colors.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
shutil.copytree(ROOT / "static", out, dirs_exist_ok=True)
print("built docs/index.html (+ static files)")
