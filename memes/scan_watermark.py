"""全库水印扫描（numpy 提速版，只读）。

判据沿用「铁盆激光眼」那次成功的思路：水印是**压在画面/留白上的低对比度文字**，
特征是局部亮度突变形成的**细笔画**，而不是大块色差。

算法：
1. 取灰度图 G
2. 用「上/下邻域均值」算局部基线 B（纵向 21px 中值），D = G - B
3. 水印笔画 = D 在 [12, 60] 之间的像素（比周围亮一点，但不是纯白高光）
4. 把这些像素聚成连通块，块要满足：
   - 宽高比偏横长（一行字）
   - 高度 6~40 px（小字尺寸，不是画面元素）
   - 宽度 40~500 px
   - 像素填充率 0.10~0.60（文字不是实心块）
   - 离图片边缘不超过 25% 边长，或紧贴角落
5. 只扫边缘带（四边各 25% + 四角），中间不扫

用法：
  python memes/scan_watermark.py            # 全库
  python memes/scan_watermark.py a.png      # 指定
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

MEMES = os.path.dirname(os.path.abspath(__file__))


def comps(mask, max_n=400):
    """简易连通块标注（4 邻域，BFS），返回 [(x0,y0,x1,y1,n)]。"""
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    out = []
    ys, xs = np.nonzero(mask)
    for sy, sx in zip(ys, xs):
        if seen[sy, sx]:
            continue
        stack = [(sy, sx)]
        seen[sy, sx] = True
        minx = maxx = sx
        miny = maxy = sy
        n = 0
        while stack:
            cy, cx = stack.pop()
            n += 1
            if cx < minx:
                minx = cx
            if cx > maxx:
                maxx = cx
            if cy < miny:
                miny = cy
            if cy > maxy:
                maxy = cy
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx2 = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx2 < w and mask[ny, nx2] and not seen[ny, nx2]:
                    seen[ny, nx2] = True
                    stack.append((ny, nx2))
            if n > 200000:
                break
        out.append((minx, miny, maxx, maxy, n))
        if len(out) > max_n:
            break
    return out


def band_means(g, half=10):
    """每行取上下 half 行窗口的均值，作为局部基线。向量化。"""
    h, w = g.shape
    k = 2 * half + 1
    pad = np.pad(g, ((half, half), (0, 0)), mode="edge")
    csum = np.cumsum(pad, axis=0)
    csum = np.vstack([np.zeros((1, w)), csum])
    # 行 y 的窗口 [y, y+2*half] 在 pad 坐标里
    lo = np.arange(h)
    hi = lo + k
    B = (csum[hi] - csum[lo]) / k
    return B


def scan(path, verbose=False):
    im = Image.open(path).convert("L")
    g = np.asarray(im, dtype=np.float32)
    h, w = g.shape
    B = band_means(g, 10)
    D = g - B

    # 水印笔画：比局部基线亮 12~60
    mask = (D >= 12) & (D <= 60)
    # 只扫最外一圈（水印贴边；画面台词气泡通常离边更远）
    edge = np.zeros_like(mask, dtype=bool)
    mx, my = int(w * 0.12), int(h * 0.12)
    edge[:my, :] = True
    edge[-my:, :] = True
    edge[:, :mx] = True
    edge[:, -mx:] = True
    mask &= edge

    hits = []
    for x0, y0, x1, y1, n in comps(mask):
        bw = x1 - x0 + 1
        bh = y1 - y0 + 1
        if not (40 <= bw <= min(600, w * 0.9)):
            continue
        if not (6 <= bh <= 40):
            continue
        fill = n / (bw * bh)
        if not (0.08 <= fill <= 0.62):
            continue
        if n < 60:
            continue
        # 必须紧贴边：块的任一边距图边 < 9%
        near = (
            x0 < w * 0.09
            or y0 < h * 0.09
            or x1 > w * 0.91
            or y1 > h * 0.91
        )
        if not near:
            continue
        hits.append(
            {
                "bbox": (x0, y0, bw, bh),
                "n": n,
                "fill": round(fill, 3),
                "meanD": round(float(D[y0 : y1 + 1, x0 : x1 + 1][mask[y0 : y1 + 1, x0 : x1 + 1]].mean()), 1)
                if n
                else 0,
            }
        )
    return {"size": (w, h), "hits": hits}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--top", type=int, default=300)
    args = ap.parse_args()

    files = args.files or [
        f for f in sorted(os.listdir(MEMES)) if f.lower().endswith(".png")
    ]
    rows = []
    for f in files:
        p = f if os.path.exists(f) else os.path.join(MEMES, f)
        if not os.path.exists(p):
            continue
        try:
            r = scan(p)
        except Exception as e:
            print(f"! {os.path.basename(p)}: {type(e).__name__} {e}")
            continue
        if r["hits"]:
            rows.append((len(r["hits"]), sum(x["n"] for x in r["hits"]), os.path.basename(p), r["size"], r["hits"]))

    rows.sort(key=lambda x: -x[1])
    print(f"扫描 {len(files)} 张，可疑 {len(rows)} 张\n")
    for cnt, total, name, size, hits in rows[: args.top]:
        print(f"{total:6d}px {cnt:2d}块 {size[0]}x{size[1]:<5} {name}")
        for hh in sorted(hits, key=lambda x: -x["n"])[:4]:
            x, y, bw, bh = hh["bbox"]
            print(f"        ({x:4d},{y:4d}) {bw:3d}x{bh:<3d} n={hh['n']:5d} fill={hh['fill']} meanD={hh['meanD']}")


main()