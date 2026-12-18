"""体检 v2：只报两类「大概率真有问题」的图。

1. 右下角水印：区域够白、灰像素量在文字量级、且集中成一小块
2. 细边框：最外 1~6px 是纯色带、且与向内 10px 处的底色明显不同（截图黑边/灰边）

用法：python memes/audit.py
"""
import os
import sys
from collections import Counter

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

MEMES = os.path.dirname(os.path.abspath(__file__))


def dist(a, b):
    return sum(abs(x - y) for x, y in zip(a, b))


def mode_of(px_list):
    return Counter(px_list).most_common(1)[0][0]


def audit(path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()

    # ---------- 水印 ----------
    x0, y0 = int(w * 0.58), int(h * 0.72)
    white = gray = 0
    gx, gy = [], []
    for y in range(y0, h):
        for x in range(x0, w):
            r, g, b = px[x, y]
            if min(r, g, b) >= 246:
                white += 1
            elif min(r, g, b) > 110 and max(r, g, b) - min(r, g, b) < 40:
                gray += 1
                gx.append(x)
                gy.append(y)
    total = max(1, (w - x0) * (h - y0))
    wm = False
    if white / total > 0.72 and 200 <= gray <= 6000 and gx:
        bw = (max(gx) - min(gx)) / max(1, (w - x0))
        bh = (max(gy) - min(gy)) / max(1, (h - y0))
        wm = bw < 0.75 and bh < 0.6

    # ---------- 细边框 ----------
    sides = {
        "上": [(x, 0) for x in range(w)],
        "下": [(x, h - 1) for x in range(w)],
        "左": [(0, y) for y in range(h)],
        "右": [(w - 1, y) for y in range(h)],
    }
    borders = {}
    for name, pts in sides.items():
        outer = [px[x, y] for x, y in pts]
        c_out = mode_of(outer)
        share = outer.count(c_out) / len(outer)
        if share < 0.9:
            continue
        # 向内第 10 像素那一条
        if name == "上":
            inner = [px[x, 10] for x in range(w)]
        elif name == "下":
            inner = [px[x, h - 11] for x in range(w)]
        elif name == "左":
            inner = [px[10, y] for y in range(h)]
        else:
            inner = [px[w - 11, y] for y in range(h)]
        c_in = mode_of(inner)
        if dist(c_out, c_in) <= 40:
            continue
        # 量带宽：从外向内连续接近 c_out 的像素数
        band = 0
        for i in range(min(20, (h if name in "左右" else w) // 2)):
            if name == "上":
                p = px[i, 0] if False else px[w // 2, i]
            elif name == "下":
                p = px[w // 2, h - 1 - i]
            elif name == "左":
                p = px[i, h // 2]
            else:
                p = px[w - 1 - i, h // 2]
            if dist(p, c_out) <= 40:
                band += 1
            else:
                break
        if 1 <= band <= 6:
            borders[name] = (c_out, band)

    return {"size": (w, h), "watermark": wm, "wm_gray": gray, "borders": borders}


def main():
    wm, bd = [], []
    n = 0
    for f in sorted(os.listdir(MEMES)):
        if not f.lower().endswith(".png"):
            continue
        n += 1
        try:
            r = audit(os.path.join(MEMES, f))
        except Exception as e:
            print(f"! {f}: {type(e).__name__}")
            continue
        if r["watermark"]:
            wm.append((f, r["wm_gray"]))
        if r["borders"]:
            bd.append((f, r["borders"]))

    print(f"共 {n} 张")
    print(f"\n【右下角水印】{len(wm)} 张")
    for f, g in sorted(wm, key=lambda x: -x[1]):
        print(f"  {g:5d}  {f}")
    print(f"\n【细边框】{len(bd)} 张")
    for f, b in bd:
        desc = " ".join(f"{k}{v[0]}x{v[1]}px" for k, v in b.items())
        print(f"  {desc}  <- {f}")


main()
